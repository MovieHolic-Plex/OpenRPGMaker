#!/usr/bin/env python3
"""
J05_B05 — Japanese Coastal & Kamakura Port Objects (j05_coast_kamakura_port)
Batch j05_b05: 수산시장·어항 경매·건어물·생선 상자 10종

1-Pass Carbon Medium pixel-art generator locked 100% to `fable-city.json`.
- Zero palette violations (pv=0)
- Binary alpha only (av=0, alpha in {0, 255})
- Zero pure black (#000000 = 0px)
- Zero baked-in people
- Form-Class A/B/C 3/4 top-down orthographic RPG perspective
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR: RGBA = (0, 0, 0, 0)


class Canvas:
    """Strict pixel-exact RGBA canvas with zero anti-aliasing and binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, min(x0, x1)), min(self.w - 1, max(x0, x1)) + 1):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, min(y0, y1)), min(self.h - 1, max(y0, y1)) + 1):
                self.px[x, y] = c

    def box(self, x0: int, y0: int, x1: int, y1: int, outline: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: int, cy: int, r: float, c: RGBA) -> None:
        ri = int(math.ceil(r))
        r2 = r * r
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= r2:
                    self.set(cx + dx, cy + dy, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, c: RGBA, thickness: float = 1.1) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        irx = max(0.1, rx - thickness)
        iry = max(0.1, ry - thickness)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                inx = (x - cx) / irx
                iny = (y - cy) / iry
                if nx * nx + ny * ny <= 1.0 and inx * inx + iny * iny > 1.0:
                    self.set(x, y, c)

    def save(self, filename: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / filename
        self.im.save(out, "PNG")
        return out


# ---------------------------------------------------------------------------
# Shared Coastal Seafood & Harbor Prop Helpers
# ---------------------------------------------------------------------------

def draw_crushed_ice_bed(cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 0) -> None:
    """Sparkling crushed-ice bed inside a display tray or foam box."""
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            v = ((x * 7 + y * 13 + seed * 5) % 11)
            if v in (0, 1):
                c = wh[6]
            elif v in (2, 3, 4):
                c = cw[5]
            elif v in (5, 6, 7):
                c = cw[4]
            elif v in (8, 9):
                c = gl[6]
            else:
                c = cw[3]
            cv.set(x, y, c)


def draw_mackerel_horiz(cv: Canvas, x: int, y: int, flip: bool = False) -> None:
    """Crisp 9x3 silvery mackerel (saba) lying on ice."""
    st = R["steel"]
    tl = R["tile"]
    wh = R["white"]
    nv = R["navy"]

    def px(dx: int, dy: int, col: RGBA) -> None:
        ox = x + (8 - dx if flip else dx)
        cv.set(ox, y + dy, col)

    # Forked tail at dx=0..1
    px(0, 0, tl[2])
    px(0, 2, tl[2])
    px(1, 1, st[4])
    # Plump torpedo body dx=2..7
    for dx in range(2, 7):
        top_c = tl[3] if dx % 2 == 0 else tl[1]  # mackerel dorsal tiger stripes
        px(dx, 0, top_c)
        px(dx, 1, wh[6] if dx in (4, 5) else st[6])
        px(dx, 2, st[4])
    # Snout & dark eye at dx=7..8
    px(7, 0, tl[2])
    px(7, 1, nv[0])  # eye
    px(7, 2, st[5])
    px(8, 1, st[4])


def draw_red_snapper(cv: Canvas, x: int, y: int, flip: bool = False) -> None:
    """Crisp 9x4 prize Japanese red snapper (madai) on ice."""
    rd = R["red"]
    pk = R["pink"]
    wh = R["white"]
    yl = R["yellow"]
    nv = R["navy"]

    def px(dx: int, dy: int, col: RGBA) -> None:
        ox = x + (8 - dx if flip else dx)
        cv.set(ox, y + dy, col)

    # Tail fin (dx=0..1)
    px(0, 0, rd[2])
    px(0, 1, rd[3])
    px(0, 3, rd[2])
    px(1, 1, rd[4])
    px(1, 2, rd[3])
    # High-backed oval snapper body (dx=2..7)
    px(3, 0, rd[3])
    px(4, 0, rd[4])
    px(5, 0, rd[3])
    for dx in range(2, 7):
        px(dx, 1, rd[4] if dx % 2 == 0 else rd[5])
        px(dx, 2, pk[4] if dx in (3, 4, 5) else rd[4])
        px(dx, 3, wh[5] if dx in (4, 5) else pk[3])
    # Head, golden ring & eye (dx=6..8)
    px(6, 1, yl[4])
    px(7, 1, nv[0])
    px(7, 2, rd[4])
    px(8, 2, rd[3])


def draw_hanging_squid(cv: Canvas, cx: int, ty: int, bright: bool = True, sway: int = 0) -> None:
    """Sun-drying butterflied white squid (surume-ika), ~7px wide x 10px tall."""
    wh = R["white"]
    kn = R["kinari"]
    pk = R["pink"]
    body_hi = wh[6] if bright else kn[4]
    body_mid = wh[5] if bright else kn[3]
    body_sh = kn[2] if bright else kn[1]
    edge_c = pk[2] if bright else kn[0]

    # Pointed triangular ear-fin hood at top (ty..ty+3)
    cv.set(cx, ty, body_hi)
    cv.hline(cx - 1, cx + 1, ty + 1, body_hi)
    cv.hline(cx - 2, cx + 2, ty + 2, body_mid)
    cv.set(cx - 3, ty + 2, edge_c)
    cv.set(cx + 3, ty + 2, edge_c)
    cv.hline(cx - 2, cx + 2, ty + 3, body_hi)
    # Mantle torso (ty+4..ty+6)
    for dy in range(4, 7):
        cv.hline(cx - 1, cx + 1, ty + dy, body_mid)
        cv.set(cx - 2, ty + dy, body_sh)
        cv.set(cx + 2, ty + dy, edge_c)
        cv.set(cx, ty + dy, body_hi)  # central translucent cartilage line
    # Trailing tentacles swaying in ocean breeze (ty+7..ty+9)
    for leg_dx in (-2, 0, 2):
        lx = cx + leg_dx // 2
        cv.set(lx, ty + 7, body_mid)
        cv.set(lx + sway, ty + 8, body_sh)
        if leg_dx != 0:
            cv.set(lx + sway, ty + 9, edge_c)


# ---------------------------------------------------------------------------
# 1. jp-j05-fish-market-stall (64x48, 4x3, Form-Class A)
# ---------------------------------------------------------------------------

def gen_fish_market_stall() -> Path:
    cv = Canvas(64, 48)
    bl = R["blue"]
    nv = R["navy"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    yl = R["yellow"]
    rd = R["red"]
    or_ = R["orange"]
    gr = R["green"]
    ku = R["kuro"]
    ap = R["asphalt"]
    tl = R["tile"]

    # --- Ground Contact Shadow (opaque, shifted down-right) ---
    cv.rect(6, 44, 61, 46, ap[0])
    cv.hline(7, 60, 47, ap[1])
    cv.rect(4, 43, 5, 45, ap[1])

    # --- Rear Steel Posts & Under-Awning Back Shelf (NO person!) ---
    for px_x in (6, 57):
        cv.vline(px_x, 12, 22, st[2])
        cv.vline(px_x + 1, 12, 22, st[4])

    # Deep shaded market interior backdrop shelf (y=14..19, x=8..56) — stacked ice coolers & crates only
    cv.rect(8, 14, 56, 19, nv[0])
    # Small stacked white styrofoam box & blue basket on rear prep shelf (x=10..21, x=43..54)
    cv.rect(10, 15, 19, 19, cw[2])
    cv.hline(10, 19, 15, cw[4])
    cv.hline(10, 19, 17, bl[2])
    cv.rect(45, 15, 54, 19, bl[1])
    cv.hline(45, 54, 15, bl[3])

    # Warm glowing harbor market light bulbs & hanging wooden price tags (`大漁` / `鮮魚`)
    for lx in (18, 32, 46):
        cv.set(lx, 14, st[3])
        cv.rect(lx - 1, 15, lx + 1, 16, yl[5])
        cv.set(lx, 17, or_[4])
    for fx in (24, 39):
        cv.rect(fx, 14, fx + 2, 18, wh[5])
        cv.set(fx + 1, 15, rd[3])
        cv.set(fx + 1, 17, nv[1])

    # --- Class A Upper Striped Harbor Awning (orthogonal 3/4 top slope y=1..10 + valance y=11..13) ---
    # Top steel ridge pole (x=4..59, y=1)
    cv.hline(4, 59, 1, st[2])
    cv.hline(5, 58, 2, st[5])

    # 8px deep 3/4 sloped blue-and-white striped tarpaulin roof (x=3..60, y=3..10)
    for x in range(3, 61):
        stripe = ((x - 3) // 4) % 2
        is_edge = x in (3, 60)
        for y in range(3, 11):
            if is_edge:
                c = nv[1]
            elif stripe == 0:
                # Vivid harbor blue stripe shaded from top-left ridge toward front crease
                if y <= 4:
                    c = bl[4]
                elif y <= 8:
                    c = bl[3]
                elif y == 9:
                    c = bl[4]  # bright front fold highlight
                else:
                    c = bl[2]
            else:
                # Crisp off-white canvas stripe
                if y <= 4:
                    c = wh[6]
                elif y <= 8:
                    c = cw[4]
                elif y == 9:
                    c = wh[6]
                else:
                    c = cw[3]
            cv.set(x, y, c)

    # Front hanging valance skirt (y=11..13) with scalloped bottom edge
    for x in range(3, 61):
        stripe = ((x - 3) // 4) % 2
        v_col = bl[1] if stripe == 0 else cw[2]
        v_hi = bl[2] if stripe == 0 else cw[3]
        cv.set(x, 11, v_hi)
        cv.set(x, 12, v_col)
        if ((x - 3) % 4) in (1, 2):
            cv.set(x, 13, nv[1] if stripe == 0 else cw[1])

    # Front steel awning support poles (x=4..5, x=58..59, y=13..21)
    for fx in (4, 58):
        cv.vline(fx, 13, 21, st[5])
        cv.vline(fx + 1, 13, 21, st[2])

    # --- Class A Main Seafood Display Counter (x=4..59, y=20..44) ---
    # 11px deep 3/4 rectangular counter top plane (y=20..30)
    cv.box(4, 20, 59, 30, wd[1], cd[3])
    cv.hline(5, 58, 20, cd[5])
    cv.hline(5, 58, 30, cd[5])  # 1px crisp front counter edge highlight
    cv.hline(4, 59, 31, dw[1])  # 1px counter overhang shadow

    # Tray 1 (Left, x=6..22, y=21..29): Stainless tray of silvery mackerel (サバ) on crushed ice
    cv.box(6, 21, 22, 29, st[2])
    cv.hline(7, 21, 21, st[5])
    draw_crushed_ice_bed(cv, 7, 22, 21, 28, seed=1)
    draw_mackerel_horiz(cv, 8, 22, flip=False)
    draw_mackerel_horiz(cv, 11, 25, flip=True)
    # Little yellow price pick on Tray 1
    cv.rect(19, 21, 21, 23, yl[4])
    cv.set(20, 22, rd[3])

    # Tray 2 (Center, x=24..41, y=21..29): Prize red snappers (真鯛) on crushed ice + shiso garnish
    cv.box(24, 21, 41, 29, bl[2])
    cv.hline(25, 40, 21, bl[4])
    draw_crushed_ice_bed(cv, 25, 22, 40, 28, seed=2)
    # Green bamboo/sasa leaf under fish
    cv.rect(26, 23, 38, 27, gr[2])
    cv.hline(27, 37, 24, gr[3])
    draw_red_snapper(cv, 26, 22, flip=False)
    draw_red_snapper(cv, 31, 25, flip=True)
    # White price card on Tray 2
    cv.rect(38, 21, 40, 23, wh[6])
    cv.set(39, 22, rd[3])

    # Tray 3 (Right, x=43..57, y=21..29): Divided shellfish clams (アサリ/サザエ) & orange prawns/squid
    cv.box(43, 21, 57, 29, st[2])
    cv.vline(50, 21, 29, st[3])
    # Left half (x=44..49): glossy dark clams & turban shells in ice water
    cv.rect(44, 22, 49, 28, tl[2])
    for cx_p, cy_p, col in [
        (45, 23, ku[2]), (47, 23, ku[4]), (48, 24, ku[1]),
        (45, 25, ku[3]), (47, 26, cw[4]), (48, 27, ku[2]),
        (45, 27, ku[4]), (46, 24, wh[5]),
    ]:
        cv.set(cx_p, cy_p, col)
    # Right half (x=51..56): bright orange boiled prawns / uni & cuttlefish strips on ice
    draw_crushed_ice_bed(cv, 51, 22, 56, 28, seed=4)
    for px_p, py_p, col in [
        (52, 23, or_[4]), (53, 23, rd[4]), (54, 24, or_[5]),
        (52, 25, or_[3]), (55, 25, or_[4]), (53, 26, rd[3]),
        (54, 27, or_[5]), (52, 27, wh[6]),
    ]:
        cv.set(px_p, py_p, col)

    # --- Front Vertical Table Legs & Harbor Wave Apron Banner (`大漁` indigo banner, y=32..44) ---
    # Sturdy cedar legs at corners + open bottom storage shelf
    cv.rect(5, 32, 7, 44, wd[2])
    cv.vline(5, 32, 44, cd[4])
    cv.rect(56, 32, 58, 44, wd[1])
    cv.vline(56, 32, 44, wd[3])

    # Under-counter lower shelf shadow & tucked styrofoam crate + blue bucket (y=39..44, x=8..55)
    cv.rect(8, 40, 55, 43, dw[0])
    # Tucked white foam crate on left under-shelf (x=10..21, y=40..44)
    cv.box(10, 40, 21, 44, cw[2], wh[5])
    cv.hline(11, 20, 42, bl[3])
    # Tucked yellow & blue tubs on right under-shelf (x=42..53, y=40..44)
    cv.box(43, 40, 52, 44, yl[2], yl[4])
    cv.hline(43, 52, 41, bl[3])

    # Indigo fishery canvas apron hanging across front of counter (x=8..55, y=32..40)
    cv.box(8, 32, 55, 40, nv[0], nv[2])
    cv.hline(9, 54, 32, bl[2])
    # Dynamic white & cyan harbor ocean-wave pattern + red sun disc emblem in center!
    cv.disc(31, 35, 2.2, rd[3])
    cv.set(30, 34, rd[4])
    for x in range(9, 55):
        wy = 38 + int(round(math.sin((x - 9) * 0.55) * 1.1))
        cv.set(x, wy, bl[4])
        if (x % 5) in (0, 1, 2):
            cv.set(x, wy - 1, wh[6])
        if wy + 1 <= 39:
            cv.set(x, wy + 1, bl[3])
    # Vertical fabric panel slits in the canvas skirt
    for sx in (21, 42):
        cv.vline(sx, 33, 40, nv[0])

    return cv.save("jp-j05-fish-market-stall.png")


# ---------------------------------------------------------------------------
# 2. jp-j05-dried-fish-rack (48x32, 3x2, Form-Class C)
# ---------------------------------------------------------------------------

def gen_dried_fish_rack() -> Path:
    cv = Canvas(48, 32)
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    tl = R["tile"]
    bl = R["blue"]
    pk = R["pink"]
    ak = R["aka"]
    wh = R["white"]
    ch = R["cha"]
    ap = R["asphalt"]

    # --- Ground Cast Shadows (open air between legs -> Class C!) ---
    cv.rect(4, 28, 9, 30, ap[0])
    cv.rect(39, 28, 44, 30, ap[0])
    cv.rect(6, 25, 10, 26, ap[1])
    cv.rect(38, 25, 42, 26, ap[1])
    cv.rect(8, 28, 41, 29, ap[1])
    cv.hline(9, 40, 29, ap[0])

    # --- Rear Timber Frame (higher & darker for 3/4 physical depth, y=2..26) ---
    cv.rect(7, 2, 8, 25, wd[1])
    cv.vline(7, 2, 25, wd[2])
    cv.rect(39, 2, 40, 25, wd[1])
    cv.hline(7, 40, 2, wd[3])
    cv.hline(7, 40, 3, wd[1])

    # 3/4 Side Depth Cross-Joists connecting rear posts (x=7,39) to front posts (x=4,42)
    cv.line(7, 2, 4, 5, cd[3])
    cv.line(8, 3, 5, 5, wd[2])
    cv.line(39, 2, 42, 5, cd[3])
    cv.line(40, 3, 43, 5, wd[2])
    # Lower side stretchers
    cv.line(7, 22, 4, 25, wd[2])
    cv.line(40, 22, 43, 25, wd[2])

    # --- Upper Row: Hanging Sun-Drying Squid & Split Mackerel on Bamboo Rod (y=5..15) ---
    # Front upper timber rail / bamboo hanging pole (x=4..43, y=5..6)
    cv.hline(4, 43, 5, cd[5])
    cv.hline(4, 43, 6, wd[3])

    # 3 Hanging white sun-drying squid (surume-ika) on left-center (cx=11, 18, 25)
    for sq_x in (11, 18, 25):
        cv.vline(sq_x, 5, 6, st[5])  # metal hook clip
        draw_hanging_squid(cv, sq_x, 7, bright=True, sway=1)

    # 2 Hanging split golden-brown mackerel himono on right (cx=32, 37)
    for hx in (32, 37):
        cv.vline(hx, 5, 6, st[5])
        # V-tail at top clip (y=7..8)
        cv.set(hx - 1, 7, st[4])
        cv.set(hx + 1, 7, st[4])
        cv.hline(hx - 1, hx + 1, 8, ch[5])
        # Butterflied golden-pink oval torso (y=9..14)
        for dy in range(9, 14):
            cv.hline(hx - 2, hx + 2, dy, ch[5] if dy < 12 else ch[4])
            cv.set(hx - 2, dy, st[4])  # silver skin rim
            cv.set(hx + 2, dy, ch[2])
            cv.set(hx, dy, wh[5])      # central white fishbone spine
        cv.hline(hx - 1, hx + 1, 14, ch[3])

    # --- Lower Slanted 3/4 Blue-Mesh Wooden Drying Tray (`干物網`, x=5..42, y=16..25) ---
    # 8px deep 3/4 slanted mesh surface (y=16..23) framed in cedar slats + 2px front rim (y=24..25)
    cv.box(5, 16, 42, 24, wd[2], tl[1])
    cv.hline(5, 42, 16, cd[4])
    # Crisp fine coastal blue-net mesh checkerboard weave inside tray (x=6..41, y=17..23)
    for my in range(17, 24):
        for mx in range(6, 42):
            cv.set(mx, my, bl[2] if (mx + my) % 2 == 0 else tl[1])

    # 4 Butterflied Horse Mackerel (`アジの開き`) laid neatly in 3/4 view across the mesh tray!
    for fx, fy in [(8, 18), (17, 18), (26, 18), (34, 18)]:
        # Heart/shield butterflied shape (6px wide x 5px deep in 3/4)
        cv.hline(fx + 1, fx + 4, fy, st[5])        # top head/collar rim
        cv.hline(fx, fx + 5, fy + 1, ak[5])        # upper salted red-pink fillet
        cv.hline(fx, fx + 5, fy + 2, pk[4])        # mid fillet
        cv.hline(fx + 1, fx + 4, fy + 3, ak[4])    # lower fillet taper
        # Silver skin outer edge & central white spine + forked tail at fy+4
        cv.set(fx, fy + 1, st[4])
        cv.set(fx + 5, fy + 1, ak[2])
        cv.vline(fx + 2, fy + 1, fy + 3, wh[5])
        cv.set(fx + 1, fy + 4, st[4])
        cv.set(fx + 4, fy + 4, st[4])

    # Front wooden lip of the mesh tray (y=24..25)
    cv.hline(5, 42, 24, cd[5])
    cv.hline(5, 42, 25, wd[2])

    # --- Front Vertical Cedar Legs (brighter & lower than rear legs, x=4..5 & x=42..43, y=5..28) ---
    for lx in (4, 42):
        cv.vline(lx, 5, 28, cd[4])
        cv.vline(lx + 1, 5, 28, wd[2])
        cv.set(lx, 5, cd[6])

    return cv.save("jp-j05-dried-fish-rack.png")


# ---------------------------------------------------------------------------
# 3. jp-j05-squid-spinner-rk (32x32, 2x2, Form-Class C)
# ---------------------------------------------------------------------------

def gen_squid_spinner_rk() -> Path:
    cv = Canvas(32, 32)
    st = R["steel"]
    cn = R["concrete"]
    cd = R["cedar"]
    wd = R["wood"]
    bl = R["blue"]
    or_ = R["orange"]
    tl = R["tile"]
    ap = R["asphalt"]

    # --- Ground Contact Shadow & Weighted Cross/Concrete Harbor Stand (y=24..30) ---
    cv.ellipse(16.5, 28.5, 9.5, 2.3, ap[0])
    # Heavy 3/4 concrete/steel stabilizing cross-base (x=9..22, y=25..29)
    cv.box(10, 25, 21, 28, cn[1], cn[3])
    cv.hline(11, 20, 25, cn[5])
    cv.hline(11, 20, 26, cn[4])
    cv.hline(10, 21, 28, cn[1])
    # Blue painted steel axle flange collar (x=13..18, y=23..25)
    cv.rect(13, 23, 18, 25, bl[2])
    cv.hline(13, 18, 23, bl[4])

    # --- Central Vertical Galvanized Spindle Mast (x=15..16, y=3..24) ---
    cv.vline(15, 3, 23, st[5])
    cv.vline(16, 3, 23, st[2])

    # --- Back-plane Spinning Squid (depth-sorted BEHIND spindle & front arms, clear air gaps!) ---
    draw_hanging_squid(cv, 10, 7, bright=False, sway=1)
    draw_hanging_squid(cv, 21, 7, bright=False, sway=1)

    # Re-stroke central spindle in front of rear squid
    cv.vline(15, 3, 23, st[6])
    cv.vline(16, 3, 23, st[2])

    # --- Upper 3/4 Rotating Wooden Cross-Frame Wheel (cx=15.5, cy=7.5, rx=12.0, ry=3.3) ---
    cv.ellipse_ring(15.5, 7.5, 12.0, 3.3, tl[4], thickness=1.0)
    # 4 Wooden radial cross-arms in 3/4 perspective
    cv.line(4, 6, 27, 9, cd[4])
    cv.line(4, 7, 27, 10, wd[2])
    cv.line(27, 6, 4, 9, cd[4])
    cv.line(27, 7, 4, 10, wd[2])

    # Lower secondary stabilizer wire hoop (cy=18.5, rx=8.5, ry=2.0) visible behind lower tentacles
    cv.ellipse_ring(15.5, 18.5, 8.5, 2.0, st[3], thickness=1.0)
    cv.hline(13, 18, 18, st[4])

    # --- Front-plane Bright Sun-Dried White Squid (3 distinct, well-separated silhouettes!) ---
    for sq_x, sq_y in [(5, 10), (15, 11), (26, 10)]:
        cv.vline(sq_x, sq_y - 2, sq_y - 1, st[6])  # stainless hanging hook clip
        draw_hanging_squid(cv, sq_x, sq_y, bright=True, sway=1)

    # --- Top Rotary Bearing Cap (orange harbor safety cap at y=2..5) ---
    cv.rect(14, 3, 17, 5, or_[3])
    cv.hline(14, 17, 2, or_[5])
    cv.set(15, 3, or_[4])

    return cv.save("jp-j05-squid-spinner-rk.png")


# ---------------------------------------------------------------------------
# 4. jp-j05-foam-fish-boxes (32x32, 2x2, Form-Class A)
# ---------------------------------------------------------------------------

def gen_foam_fish_boxes() -> Path:
    cv = Canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    rd = R["red"]
    gl = R["glass"]
    tl = R["tile"]
    ap = R["asphalt"]

    # --- Wet Dock Puddle & Opaque Cast Shadows (y=26..30) ---
    cv.rect(3, 26, 20, 28, ap[0])
    cv.rect(11, 28, 30, 30, ap[0])
    # Melting ice water puddle at bottom-left (x=3..10, y=27..29)
    cv.rect(3, 27, 9, 29, tl[1])
    cv.hline(4, 8, 28, gl[3])
    cv.set(5, 28, wh[6])  # fallen ice cube
    cv.set(8, 29, cw[5])

    # =========================================================================
    # Stack A (Rear-Left, x=2..19, y=3..26): 2-High Sealed Styrofoam Boxes
    # =========================================================================
    # 1) Lower rear box front wall (x=2..19, y=16..26)
    cv.box(2, 16, 19, 26, cw[1], wh[4])
    cv.vline(3, 17, 25, wh[6])
    cv.vline(18, 17, 25, cw[2])
    cv.hline(2, 19, 17, cw[0])  # lid seam shadow
    # Vivid blue packing tape band around lower box
    cv.hline(2, 19, 21, bl[3])
    cv.hline(2, 19, 22, bl[2])
    # Molded recessed finger grip
    cv.hline(8, 12, 19, cw[2])

    # 2) Upper rear box (x=2..19, y=3..16) with 7px deep 3/4 flat lid (y=3..9)!
    # 3/4 Top Lid Face (y=3..9)
    cv.box(2, 3, 19, 9, cw[2], wh[6])
    cv.rect(4, 4, 17, 8, wh[5])      # molded recessed lid center panel
    cv.hline(3, 18, 9, wh[6])        # crisp 1px front top edge highlight
    # Crossed vivid blue packing tape straps across the 3/4 top lid!
    cv.vline(6, 3, 9, bl[4])
    cv.vline(15, 3, 9, bl[4])
    # Shipping tag sticker on lid
    cv.rect(9, 5, 13, 7, cw[5])
    cv.hline(10, 12, 6, rd[3])

    # Upper rear box front vertical wall (y=10..16)
    cv.hline(2, 19, 10, cw[2])       # 1px lid overhang shadow
    cv.rect(2, 11, 19, 16, wh[5])
    cv.vline(2, 10, 16, cw[2])
    cv.vline(19, 10, 16, cw[1])
    cv.vline(6, 10, 15, bl[3])       # vertical tape strap continuing down front face
    cv.vline(15, 10, 15, bl[3])
    # Red circular `鮮` fishery stamp on front face
    cv.rect(10, 12, 11, 13, rd[3])

    # =========================================================================
    # Box B (Front-Right, x=11..29, y=11..29): Open Styrofoam Crate Brimming with Fish & Ice
    # =========================================================================
    # 8px deep 3/4 Open Top Rim & Crushed-Ice Cavity (x=11..29, y=11..18)
    cv.box(11, 11, 29, 18, cw[2], wh[6])
    # 2px thick insulated styrofoam rim around cavity
    cv.hline(12, 28, 12, wh[5])
    cv.vline(12, 12, 17, wh[6])
    cv.vline(28, 12, 17, cw[3])
    # Inner crushed-ice bed (x=13..27, y=13..17)
    draw_crushed_ice_bed(cv, 13, 13, 27, 17, seed=7)
    # Brimming silvery mackerel & prize red snapper nestled in the ice!
    draw_mackerel_horiz(cv, 13, 13, flip=False)
    draw_red_snapper(cv, 19, 14, flip=True)
    # Extra sparkling ice chunks tucked over fish tails
    cv.set(14, 16, wh[6])
    cv.set(18, 13, gl[6])
    cv.set(26, 17, wh[6])

    # Crisp 1px bright front rim of open foam box (y=18) + 1px rim shadow (y=19)
    cv.hline(11, 29, 18, wh[6])
    cv.hline(12, 28, 19, cw[3])

    # Front vertical molded wall of Box B (x=11..29, y=20..28)
    cv.rect(11, 20, 29, 28, wh[5])
    cv.vline(11, 19, 28, cw[2])
    cv.vline(12, 20, 27, wh[6])  # sunlit left corner rib
    cv.vline(28, 20, 27, cw[3])  # shaded right corner rib
    cv.vline(29, 19, 28, cw[1])
    cv.hline(11, 29, 28, cw[1])
    # Vivid blue harbor tape band & molded grip recess + blue fishery stencil
    cv.hline(11, 29, 24, bl[3])
    cv.hline(11, 29, 25, bl[2])
    cv.hline(18, 22, 21, cw[2])  # finger recess
    cv.set(15, 22, bl[2])
    cv.set(16, 22, bl[2])
    cv.set(25, 22, rd[3])

    return cv.save("jp-j05-foam-fish-boxes.png")


# ---------------------------------------------------------------------------
# 5. jp-j05-blue-fish-crates (32x32, 2x2, Form-Class A)
# ---------------------------------------------------------------------------

def gen_blue_fish_crates() -> Path:
    cv = Canvas(32, 32)
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    or_ = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    tl = R["teal"]
    gr = R["green"]
    st = R["steel"]
    ap = R["asphalt"]

    # --- Ground Contact Shadow (y=26..30) ---
    cv.rect(3, 27, 29, 30, ap[0])
    cv.hline(4, 28, 26, ap[1])

    # =========================================================================
    # Left-Center 3-High Perforated Fishery Crate Stack (x=2..19, y=3..28)
    # =========================================================================
    # 1) Bottom Blue Mesh Crate (x=2..19, y=20..28)
    cv.box(2, 20, 19, 28, nv[1], bl[2])
    cv.hline(2, 19, 20, nv[0])       # upper crate shadow seam
    cv.vline(3, 21, 27, bl[4])       # left molded corner pillar
    cv.vline(18, 21, 27, bl[1])      # right corner pillar
    for vx in range(5, 17, 2):
        for vy in (22, 24, 26):
            cv.set(vx, vy, nv[0])    # perforated mesh slots

    # 2) Middle Vivid Yellow Mesh Crate (x=2..19, y=12..19)
    cv.box(2, 12, 19, 19, or_[1], yl[3])
    cv.hline(3, 18, 12, yl[1])
    cv.vline(3, 13, 18, yl[5])
    cv.vline(18, 13, 18, yl[2])
    # Center oval carry handle cutout
    cv.hline(9, 12, 14, nv[0])
    for vx in (5, 7, 14, 16):
        for vy in (15, 17):
            cv.set(vx, vy, yl[1])

    # 3) Top Vivid Harbor-Blue Mesh Crate (x=2..19, y=3..12) with 7px deep 3/4 Open Top!
    # 7px deep 3/4 Rectangular Top Opening (y=3..9)
    cv.box(2, 3, 19, 9, bl[2], nv[0])
    cv.hline(3, 18, 3, bl[4])
    cv.vline(3, 4, 8, bl[4])
    cv.vline(18, 4, 8, bl[3])
    # Visible inner back wall mesh of the open top crate (y=4..6)
    cv.rect(4, 4, 17, 6, bl[1])
    for vx in range(5, 17, 2):
        cv.set(vx, 5, nv[0])
    # Gleaming silvery catch / white cotton work towel tucked inside crate bottom (y=7..8)
    cv.rect(4, 7, 17, 8, nv[0])
    draw_mackerel_horiz(cv, 5, 6, flip=False)
    cv.rect(14, 6, 17, 8, wh[5])     # folded white deck towel/gloves

    # Crisp 1px bright front rim of top blue crate (y=9) + vertical front face (y=10..12)
    cv.hline(2, 19, 9, bl[5])
    cv.rect(2, 10, 19, 12, bl[3])
    cv.vline(2, 9, 12, nv[1])
    cv.vline(19, 9, 12, nv[1])
    cv.vline(3, 10, 12, bl[4])
    cv.hline(9, 12, 11, nv[0])       # top crate handle slot

    # =========================================================================
    # Right Side: Pair of Tall White Japanese Fish-Market Rubber Deck Boots (`白長靴`)
    # =========================================================================
    # Rear-left boot (x=20..25, y=12..26)
    cv.ellipse(22.5, 13.0, 2.5, 1.3, nv[0])         # 3/4 dark boot opening
    cv.ellipse_ring(22.5, 13.0, 2.6, 1.4, cw[4])
    cv.rect(20, 14, 24, 23, cw[3])
    cv.vline(20, 14, 23, cw[1])
    cv.vline(21, 14, 23, wh[5])
    cv.hline(21, 24, 15, rd[3])                      # classic red cuff stripe
    cv.rect(20, 23, 25, 25, cw[4])                   # boot toe
    cv.hline(20, 25, 26, bl[2])                      # heavy blue rubber sole

    # Front-right boot (x=23..29, y=14..28) slightly forward in 3/4
    cv.ellipse(25.5, 15.0, 2.6, 1.3, nv[0])         # 3/4 dark boot cuff opening
    cv.ellipse_ring(25.5, 15.0, 2.7, 1.4, wh[6])
    cv.rect(23, 16, 27, 25, wh[5])
    cv.vline(23, 16, 26, cw[2])
    cv.vline(24, 16, 25, wh[6])                      # glossy white rubber highlight
    cv.vline(27, 16, 25, cw[3])
    cv.hline(24, 27, 17, rd[3])                      # matching red cuff band
    # Molded vamp & toe pointing right (x=23..29, y=24..27)
    cv.rect(23, 25, 29, 27, wh[5])
    cv.hline(25, 28, 25, wh[6])
    cv.set(29, 25, cw[2])
    cv.hline(23, 29, 28, bl[2])                      # sturdy blue non-slip deck sole

    # =========================================================================
    # Foreground Coiled Teal-Green Harbor Washdown Hose & Brass Spray Nozzle
    # =========================================================================
    # Coiled hose loop in front of crates & boots (x=7..23, y=25..30)
    cv.ellipse_ring(15.0, 28.0, 7.2, 2.1, tl[1], thickness=1.8)
    cv.ellipse_ring(15.0, 27.6, 6.8, 1.8, tl[3], thickness=1.2)
    cv.hline(11, 18, 26, gr[4])      # top sunlit hose arc
    cv.hline(12, 19, 29, tl[2])      # front lower hose arc
    # Brass washdown nozzle tip resting at x=20..23, y=28..29
    cv.hline(20, 22, 29, yl[4])
    cv.set(23, 29, st[5])

    return cv.save("jp-j05-blue-fish-crates.png")


# ---------------------------------------------------------------------------
# 6. jp-j05-fish-net-mound (48x32, 3x2, Form-Class C)
# ---------------------------------------------------------------------------

def gen_fish_net_mound() -> Path:
    cv = Canvas(48, 32)
    tl = R["teal"]
    md = R["midori"]
    wd = R["wood"]
    cd = R["cedar"]
    st_r = R["straw"]
    cr = R["cream"]
    or_ = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]
    ap = R["asphalt"]

    # --- Ground Contact Shadow & Weathered Dock Wooden Pallet Edges (y=24..30) ---
    cv.ellipse(24.5, 26.5, 20.5, 4.2, ap[0])
    # Cedar pallet slats peeking out under front-left and front-right of net mound
    for px_x in (6, 13, 21, 30, 38):
        cv.rect(px_x, 26, px_x + 4, 28, cd[3])
        cv.hline(px_x, px_x + 4, 26, cd[5])
        cv.hline(px_x, px_x + 4, 28, wd[1])

    # --- 3 Overlapping Folded Teal-Green Fishing Net Swells (x=4..44, y=6..27) ---
    mounds = [
        # (cx, cy, rx, ry, seed_offset)
        (33.0, 18.0, 10.5, 7.5, 3),   # Right folded net bundle
        (17.5, 16.0, 13.0, 9.2, 0),   # Main towering left-center net bundle
        (24.0, 21.5, 12.0, 6.0, 5),   # Front draped net apron fold
    ]
    for mcx, mcy, mrx, mry, mseed in mounds:
        x0 = int(mcx - mrx - 1)
        x1 = int(mcx + mrx + 1)
        y0 = int(mcy - mry - 1)
        y1 = int(mcy + mry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - mcx) / mrx
                ny = (y - mcy) / mry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    # Directional top-left sunlight + woven 2px diamond knot texture
                    light = -0.55 * nx - 0.65 * ny
                    knot = ((x + y + mseed) % 3 == 0) or (((x - y + mseed) % 4) == 0)
                    if d2 > 0.84:
                        c = tl[0] if ny > 0 else md[1]
                    elif light > 0.30:
                        c = tl[4] if knot else md[4]
                    elif light > -0.08:
                        c = tl[3] if knot else md[3]
                    elif light > -0.42:
                        c = tl[2] if knot else md[2]
                    else:
                        c = tl[1] if knot else md[0]
                    cv.set(x, y, c)

    # Deep fold crease lines separating overlapping net rolls for crisp readability
    for x in range(10, 31):
        fy = 18 + int(round(math.sin((x - 10) * 0.25) * 1.6))
        cv.set(x, fy, tl[0])
        cv.set(x, fy - 1, tl[4])
    for x in range(25, 41):
        fy = 15 + (x - 25) // 4
        if cv.get(x, fy)[3] == 255:
            cv.set(x, fy, md[0])

    # --- Snaking Cream/Hemp Head-Rope Strung with Glowing Orange Net Floats ---
    rope_pts = [
        (7, 18), (9, 16), (11, 14), (14, 13), (17, 12), (20, 13),
        (23, 15), (26, 17), (29, 17), (32, 16), (35, 15), (38, 16), (41, 19),
    ]
    for i in range(len(rope_pts) - 1):
        x0, y0 = rope_pts[i]
        x1, y1 = rope_pts[i + 1]
        cv.line(x0, y0, x1, y1, cr[4])
        cv.set(x0, y0 + 1, st_r[2])

    # 6 Glowing Orange Oval Cylindrical Floats strung along the rope
    for fx, fy in [(9, 16), (15, 12), (21, 14), (28, 17), (35, 15), (40, 19)]:
        cv.rect(fx - 1, fy - 1, fx + 2, fy + 1, or_[3])
        cv.hline(fx - 1, fx + 1, fy - 1, or_[5])
        cv.set(fx, fy - 1, wh[6])     # crisp sun glint
        cv.hline(fx - 1, fx + 2, fy + 1, rd[2])

    # --- 3 Vintage Japanese Blown-Glass Fishing Balls (`浮き玉 / ukidama`) in Hemp Netting ---
    ukidama_specs = [
        (17, 20, 3.3),  # Large foreground aqua glass float
        (32, 21, 2.9),  # Medium right aqua glass float
        (24, 10, 2.5),  # Upper crown glass float
    ]
    for ux, uy, ur in ukidama_specs:
        # Outer dark glass contour + luminous sea-glass sphere interior
        cv.disc(ux, uy, ur + 0.3, gl[1])
        cv.disc(ux, uy, ur - 0.3, gl[3])
        cv.disc(ux - 1, uy - 1, max(1.1, ur - 1.2), gl[5])
        # Criss-cross knotted hemp cord mesh wrapping the glass ball
        ri = int(round(ur))
        for d in range(-ri, ri + 1):
            if abs(d) <= ri - 1:
                cv.set(ux + d, uy, st_r[3])
                cv.set(ux, uy + d, st_r[2])
        # Specular glass highlight on top-left
        cv.set(ux - 1, uy - 1, wh[6])
        cv.set(ux - 1, uy - 2, gl[6])

    return cv.save("jp-j05-fish-net-mound.png")


# ---------------------------------------------------------------------------
# 7. jp-j05-octopus-traps-pile (48x32, 3x2, Form-Class C)
# ---------------------------------------------------------------------------

def draw_takotsubo_horiz(cv: Canvas, x: int, y: int, mouth_left: bool = True, salt: bool = False) -> None:
    """
    12x8 horizontal 3/4 terracotta octopus trap pot (takotsubo).
    Shows bulbous clay amphora body, neck constriction, rolled lip, and dark 3/4 oval mouth.
    """
    br = R["brick"]
    ak = R["aka"]
    ik = R["ink"]
    kn = R["kinari"]

    def px(dx: int, dy: int, col: RGBA) -> None:
        ox = x + (dx if mouth_left else (11 - dx))
        cv.set(ox, y + dy, col)

    # Bulbous rounded terracotta body (dx=3..11, dy=0..7)
    row_spans = {
        0: (5, 9),
        1: (3, 10),
        2: (2, 11),
        3: (2, 11),
        4: (2, 11),
        5: (2, 11),
        6: (3, 10),
        7: (5, 9),
    }
    for dy, (xa, xb) in row_spans.items():
        for dx in range(xa, xb + 1):
            if dy == 0 or dy == 7 or dx == xb:
                c = br[1]
            elif dy == 1:
                c = ak[6] if dx in (5, 6, 7) else br[5]
            elif dy in (2, 3):
                c = br[5] if dx < 8 else br[4]
            elif dy in (4, 5):
                c = br[3] if dx < 9 else br[2]
            else:
                c = br[2]
            px(dx, dy, c)

    # Rolled terracotta mouth rim (dx=0..3, dy=1..6) & deep dark hollow interior
    for dy in range(1, 7):
        px(2, dy, br[5] if dy <= 3 else br[3])
        px(3, dy, br[2])
    for dy in range(2, 6):
        px(0, dy, br[4] if dy <= 3 else br[2])
        px(1, dy, ik[0])  # unmistakable dark clay pot opening!
        px(2, dy, br[0])
    px(1, 1, br[5])
    px(1, 6, br[1])

    # Optional white sea-salt / barnacle mineral flecks
    if salt:
        px(7, 2, kn[5])
        px(8, 3, kn[4])
        px(6, 5, kn[3])


def gen_octopus_traps_pile() -> Path:
    cv = Canvas(48, 32)
    wd = R["wood"]
    cd = R["cedar"]
    br = R["brick"]
    ak = R["aka"]
    ik = R["ink"]
    st_r = R["straw"]
    cr = R["cream"]
    ap = R["asphalt"]

    # --- Ground Contact Shadow & Wooden Cradle Chock Wedges (y=24..30) ---
    cv.rect(4, 26, 44, 29, ap[0])
    cv.hline(6, 43, 30, ap[1])
    # Timber cradle beam keeping bottom terracotta pots from rolling
    cv.rect(4, 25, 36, 27, wd[2])
    cv.hline(4, 36, 25, cd[4])
    cv.rect(4, 23, 6, 27, cd[3])
    cv.rect(34, 23, 36, 27, wd[3])

    # --- Bottom Tier: 3 Horizontal Terracotta Takotsubo Pots (y=18..25) ---
    draw_takotsubo_horiz(cv, 4, 18, mouth_left=True, salt=True)
    draw_takotsubo_horiz(cv, 14, 18, mouth_left=True, salt=False)
    draw_takotsubo_horiz(cv, 24, 18, mouth_left=True, salt=True)

    # --- Middle Tier: 2 Pots Nestled in Valleys (y=11..18) ---
    draw_takotsubo_horiz(cv, 9, 11, mouth_left=True, salt=False)
    draw_takotsubo_horiz(cv, 19, 11, mouth_left=True, salt=True)

    # --- Top Crown Pot (y=5..12) ---
    draw_takotsubo_horiz(cv, 14, 5, mouth_left=True, salt=True)

    # --- Right Foreground Upright Takotsubo Pot + Coiled Hemp Mainline Rope ---
    # Upright pot (x=35..43, y=13..26) showing top 3/4 elliptical clay rim & hollow mouth!
    cv.ellipse(39.0, 21.0, 4.4, 5.3, br[1])
    cv.ellipse(38.8, 20.8, 3.6, 4.5, br[3])
    cv.ellipse(38.2, 20.4, 2.5, 3.6, br[5])
    cv.vline(36, 18, 22, ak[6])
    # Top 3/4 circular mouth collar (cx=39, cy=14.5, rx=3.7, ry=2.1)
    cv.ellipse(39.0, 14.5, 3.8, 2.1, br[2])
    cv.ellipse(38.9, 14.4, 3.4, 1.8, br[5])
    cv.ellipse(39.0, 14.5, 2.2, 1.0, ik[0])
    # Hemp binding collar tied around neck of upright pot (y=16..17)
    cv.hline(36, 42, 16, cr[4])
    cv.hline(36, 42, 17, st_r[2])

    # Thick weathered hemp mainline rope stringing all the takotsubo necks together!
    rope_chain = [
        (17, 8), (13, 13), (22, 14), (27, 17), (32, 20), (36, 17), (40, 24),
    ]
    for i in range(len(rope_chain) - 1):
        x0, y0 = rope_chain[i]
        x1, y1 = rope_chain[i + 1]
        cv.line(x0, y0, x1, y1, cr[4])
        cv.set(x0, y0 + 1, st_r[2])

    # Neat coiled hemp rope bundle on dock at front-right (x=32..44, y=24..29)
    cv.ellipse(38.0, 26.8, 5.8, 2.6, st_r[1])
    cv.ellipse_ring(38.0, 26.5, 5.2, 2.2, cr[4], thickness=1.1)
    cv.ellipse_ring(38.0, 26.3, 3.3, 1.3, cr[5], thickness=1.0)
    cv.set(38, 26, st_r[2])

    return cv.save("jp-j05-octopus-traps-pile.png")


# ---------------------------------------------------------------------------
# 8. jp-j05-lobster-cages (48x32, 3x2, Form-Class A)
# ---------------------------------------------------------------------------

def draw_cylindrical_kago(cv: Canvas, cx: int, top_y: int, h_body: int, accent_blue: bool = True) -> None:
    """
    Class A cylindrical Japanese crab/eel mesh trap (`カニ籠`, rx=6.5 -> 14px wide)
    with full 7px deep 3/4 elliptical top cap (ry=3.2) + vertical netted side wall.
    """
    st = R["steel"]
    tl = R["teal"]
    ku = R["kuro"]
    bl = R["blue"]
    or_ = R["orange"]
    ik = R["ink"]
    wh = R["white"]

    rx = 6.5
    ry = 3.1
    top_cy = top_y + 3.1
    bot_cy = top_cy + h_body

    # 1) Vertical cylindrical netted drum body between top_cy and bot_cy
    x0 = int(math.floor(cx - rx))
    x1 = int(math.ceil(cx + rx))
    for y in range(int(top_cy), int(bot_cy) + 1):
        for x in range(x0, x1 + 1):
            if abs(x - cx) <= rx:
                is_border = abs(x - cx) >= rx - 1.0
                if is_border:
                    cv.set(x, y, st[4] if x < cx else st[1])
                else:
                    # Woven dark-teal mesh with smooth cylindrical volume shading + orange inner funnel
                    mesh = ((x + y) % 2 == 0)
                    if abs(x - cx) <= 2.0 and (top_cy + 2 <= y <= top_cy + 5):
                        c = or_[3] if mesh else ku[1]
                    elif x < cx - 1:
                        c = tl[3] if mesh else tl[0]
                    elif x <= cx + 2:
                        c = tl[2] if mesh else ku[1]
                    else:
                        c = tl[1] if mesh else ik[0]
                    cv.set(x, y, c)

    # Bottom 3/4 elliptical iron hoop ring
    for x in range(x0, x1 + 1):
        nx = (x - cx) / rx
        if abs(nx) <= 1.0:
            by = int(round(bot_cy + math.sqrt(max(0.0, 1.0 - nx * nx)) * (ry * 0.75)))
            cv.set(x, by, st[3] if x < cx else st[1])
            cv.set(x, by - 1, ku[1])
            # Middle reinforcing steel hoop
            my = int(round((top_cy + bot_cy) * 0.5 + math.sqrt(max(0.0, 1.0 - nx * nx)) * (ry * 0.5)))
            cv.set(x, my, st[3] if x < cx else st[2])

    # White plastic ID tag tied to front of cage
    cv.rect(cx + 2, int(top_cy) + 3, cx + 3, int(top_cy) + 5, wh[5])

    # 2) Full 7px-tall 3/4 Elliptical Top Cap (Class A barrel/cylinder contract!)
    for y in range(int(top_cy - ry - 1), int(top_cy + ry + 2)):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - top_cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.72:
                    # Thick wrapped rim ring (blue bumper wrap or bright galvanized steel)
                    if accent_blue:
                        c = bl[5] if ny > 0.2 else (bl[4] if nx < 0 else bl[2])
                    else:
                        c = st[6] if ny > 0.2 else (st[5] if nx < 0 else st[3])
                elif d2 <= 0.16:
                    # Center circular bait/entry funnel mouth!
                    c = ik[0]
                elif d2 <= 0.30:
                    c = or_[4]  # vivid orange funnel collar ring
                else:
                    # Top diamond net mesh plane
                    c = tl[3] if ((x + y) % 2 == 0) else ku[1]
                cv.set(x, y, c)


def gen_lobster_cages() -> Path:
    cv = Canvas(48, 32)
    or_ = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    ap = R["asphalt"]

    # --- Ground Contact Shadow (y=26..30) ---
    cv.rect(4, 27, 45, 30, ap[0])
    cv.hline(3, 44, 26, ap[1])

    # --- Bottom Row: 2 Cylindrical Mesh Crab/Lobster Cages (left cx=10, mid cx=24) ---
    draw_cylindrical_kago(cv, 10, top_y=13, h_body=11, accent_blue=False)
    draw_cylindrical_kago(cv, 24, top_y=13, h_body=11, accent_blue=True)

    # --- Upper Row: 2 Neatly Stacked Cylindrical Mesh Cages (full 7px 3/4 elliptical tops!) ---
    draw_cylindrical_kago(cv, 10, top_y=2, h_body=10, accent_blue=True)
    draw_cylindrical_kago(cv, 24, top_y=4, h_body=9, accent_blue=False)

    # --- Right Side: Yellow/Red Marker Buoy behind Plump 3/4 Cylindrical Coiled Orange Poly Rope ---
    # Yellow-and-red harbor marker buoy tucked behind-right of rope coil (x=38..44, y=8..16)
    cv.box(39, 9, 44, 15, rd[2], yl[4])
    cv.hline(40, 43, 8, yl[5])
    cv.hline(39, 44, 12, rd[3])
    cv.set(40, 9, wh[6])

    # Vertical cylindrical stack of coiled vivid orange rope (cx=38.0, y=15..28)
    rcx = 38.0
    rrx = 5.8
    for ry_layer in range(25, 17, -2):
        cv.ellipse(rcx, float(ry_layer), rrx, 2.6, rd[2])
        cv.ellipse(rcx, float(ry_layer - 0.5), rrx - 0.3, 2.3, or_[3])
        cv.hline(34, 41, ry_layer + 1, or_[4])
    # Full 6px deep 3/4 Elliptical Top Face of Coiled Rope Drum (cy=16.5, rx=5.6, ry=2.8)
    cv.ellipse(rcx, 16.5, 5.6, 2.8, or_[4])
    cv.ellipse_ring(rcx, 16.5, 5.4, 2.7, or_[5], thickness=1.1)
    cv.ellipse_ring(rcx, 16.5, 3.7, 1.8, rd[3], thickness=0.9)
    cv.ellipse(rcx, 16.5, 1.8, 0.9, ap[0])  # unobstructed dark hollow center of rope coil!

    # Trailing orange rope lead linking cages to the rope coil
    cv.line(29, 10, 34, 15, or_[4])
    cv.line(30, 11, 34, 16, rd[2])

    return cv.save("jp-j05-lobster-cages.png")


# ---------------------------------------------------------------------------
# 9. jp-j05-ice-machine-port (48x48, 3x3, Form-Class A)
# ---------------------------------------------------------------------------

def gen_ice_machine_port() -> Path:
    cv = Canvas(48, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["tile"]
    gl = R["glass"]
    cn = R["concrete"]
    ku = R["kuro"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    gr = R["green"]
    ch = R["cha"]
    ap = R["asphalt"]

    # --- Ground Contact Shadow & Raised Harbor Concrete Pad (x=4..44, y=38..46) ---
    cv.rect(6, 44, 45, 46, ap[0])
    cv.hline(7, 44, 47, ap[1])
    # 3/4 Concrete Equipment Pad (top face y=38..41, front curb y=42..44)
    cv.box(4, 38, 42, 44, cn[0], cn[2])
    cv.rect(5, 39, 41, 41, cn[4])
    cv.hline(5, 41, 41, cn[5])  # crisp front edge of concrete pad

    # --- Main Orthogonal Ice Dispenser Unit Body (x=7..38, y=3..40) ---
    # 1) 9px Deep 3/4 Flat Brushed-Stainless Roof Top Deck (x=7..38, y=3..11) — Class A!
    cv.box(7, 3, 38, 11, st[2], st[4])
    cv.rect(8, 4, 37, 10, st[5])
    cv.hline(7, 38, 11, st[6])  # 1px crisp front roof edge highlight
    cv.hline(7, 38, 12, st[1])  # 1px roof overhang shadow

    # Rooftop Compressor/Condenser Unit on Left of Roof (x=10..21, y=4..9)
    cv.box(10, 4, 21, 9, st[2], st[3])
    cv.hline(11, 20, 4, cw[4])
    cv.ellipse(15.5, 6.5, 3.2, 1.8, ku[1])   # dark circular condenser fan grille
    cv.set(15, 6, st[4])
    # Rooftop Ice-Hopper Inspection Hatch on Right of Roof (x=25..35, y=5..9)
    cv.box(25, 5, 35, 9, st[2], cw[3])
    cv.hline(26, 34, 5, wh[5])
    cv.set(27, 7, st[2])
    cv.set(33, 7, st[2])

    # 2) Upper Stainless-Steel Ice Silo Hopper Facade (x=7..38, y=13..22)
    cv.box(7, 13, 38, 22, st[1], st[4])
    cv.vline(8, 13, 21, st[6])               # sunlit left stainless bevel
    cv.vline(37, 13, 21, st[2])              # shaded right stainless bevel
    cv.vline(18, 13, 21, st[3])              # vertical stainless panel seam
    cv.vline(28, 13, 21, st[3])
    # Subtle coastal salt-air rust streaks below roof rivets
    cv.vline(12, 13, 15, ch[4])
    cv.set(33, 13, or_[2])
    cv.set(33, 14, ch[4])

    # Vivid Harbor-Blue Fascia Sign Band (`氷 ICE`, x=9..36, y=15..20)
    cv.box(9, 15, 36, 20, nv[1], bl[2])
    cv.hline(10, 35, 15, bl[4])
    # Crisp 5x5 white pixel kanji `氷` (Ice) on left-center (x=12..16, y=15..19)
    cv.vline(14, 15, 19, wh[6])
    cv.set(13, 15, wh[6])
    cv.hline(12, 13, 17, wh[6])
    cv.set(12, 18, wh[6])
    cv.set(16, 16, wh[6])
    cv.hline(15, 16, 18, wh[6])
    # Bold white `ICE` pixel letters on right of blue band (x=20..31, y=16..19)
    # 'I'
    cv.vline(21, 16, 19, wh[6])
    # 'C'
    cv.hline(24, 26, 16, wh[6])
    cv.vline(24, 16, 19, wh[6])
    cv.hline(24, 26, 19, wh[6])
    # 'E'
    cv.vline(28, 16, 19, wh[6])
    cv.hline(28, 30, 16, wh[6])
    cv.hline(28, 29, 17, cw[5])
    cv.hline(28, 30, 19, wh[6])
    # Yellow/dark hazard corner ticks at right of sign
    for hx in range(32, 36):
        cv.set(hx, 18, yl[4] if hx % 2 == 0 else ku[1])
        cv.set(hx, 19, ku[1] if hx % 2 == 0 else yl[4])

    # 3) Mid-body horizontal stainless drip-ledge (y=22..23)
    cv.hline(7, 38, 22, st[5])
    cv.hline(7, 38, 23, st[1])

    # 4) Lower Harbor-Blue Dispenser Cabinet & Chute Alcove (x=7..38, y=24..40)
    cv.box(7, 24, 38, 40, nv[0], bl[2])
    cv.vline(8, 24, 39, bl[4])
    cv.vline(37, 24, 39, bl[1])
    # Weathered salt/rust patina along bottom skirt (y=38..39)
    cv.hline(8, 20, 39, tl[2])
    cv.set(11, 38, ch[3])
    cv.set(16, 39, ch[4])

    # Left Control Panel & Louvered Vent (x=10..18, y=26..37)
    cv.box(10, 26, 18, 32, st[2], st[5])
    cv.rect(11, 27, 14, 29, ku[1])           # digital counter window
    cv.set(12, 28, gr[4])                    # glowing green ready digit
    cv.set(16, 27, gr[4])                    # green indicator LED
    cv.set(16, 29, rd[4])                    # red stop button
    cv.hline(11, 17, 31, yl[4])              # coin/token slot highlight
    # Lower louvered exhaust grille (x=10..18, y=34..37)
    for ly in range(34, 38):
        cv.hline(10, 18, ly, st[1] if ly % 2 == 0 else st[3])

    # Right-Center Recessed Dark Stainless Ice-Chute Bay (x=20..36, y=25..39)
    cv.box(20, 25, 36, 39, nv[0], st[1])
    cv.rect(21, 26, 35, 38, ku[1])

    # Projecting 3/4 Angled Galvanized Ice Chute & Blue Rubber Spout (x=23..33, y=25..35)
    # 5px deep 3/4 sloped top hood of chute (y=25..29)
    cv.box(23, 25, 33, 29, st[2], st[5])
    cv.hline(24, 32, 26, cw[5])
    cv.hline(23, 33, 29, wh[5])              # front hood edge
    # Angled chute throat & blue flexible nozzle curtain (y=30..34)
    cv.rect(24, 30, 32, 32, st[3])
    cv.vline(24, 30, 32, st[5])
    cv.rect(25, 33, 31, 34, bl[3])
    cv.hline(26, 30, 34, nv[0])              # dark spout mouth opening
    # Steel pull-lever & chain on right of chute (x=34, y=27..33)
    cv.vline(34, 27, 32, st[4])
    cv.set(34, 33, yl[4])

    # Right Exterior Insulated Water Conduit Pipe & Blue Shutoff Valve (x=39..41, y=13..39)
    cv.vline(39, 13, 39, cw[5])
    cv.vline(40, 13, 39, cw[3])
    cv.hline(38, 40, 17, st[3])              # pipe clamp
    cv.hline(38, 40, 31, st[3])
    cv.disc(40, 24, 1.5, rd[3])              # red valve wheel

    # --- Overflowing Blue Catch Tub + Sparkling Melting Crushed-Ice Spill (x=21..43, y=35..45) ---
    # Wet dark-cyan meltwater puddle spreading over concrete pad onto dock (x=19..43, y=41..45)
    cv.ellipse(32.0, 43.2, 11.0, 2.4, tl[1])
    cv.ellipse(32.5, 43.0, 8.5, 1.7, gl[2])

    # Blue fishery catch tub sitting directly under spout (x=22..34, y=36..42)
    cv.box(22, 36, 34, 42, nv[1], bl[3])
    cv.hline(22, 34, 37, bl[4])
    # Mound of sparkling crushed ice heaping above the tub & spilling onto the pad (x=23..40, y=34..43)
    ice_blobs = [
        (28.0, 36.2, 4.8, 2.2),
        (34.5, 41.5, 5.2, 2.0),
        (26.5, 42.2, 3.2, 1.4),
    ]
    for icx, icy, irx, iry in ice_blobs:
        x0, x1 = int(icx - irx), int(icx + irx)
        y0, y1 = int(icy - iry), int(icy + iry)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - icx) / irx
                ny = (y - icy) / iry
                if nx * nx + ny * ny <= 1.0:
                    v = (x * 5 + y * 9) % 7
                    if ny < -0.2 or v in (0, 1):
                        c = wh[6]
                    elif v in (2, 3):
                        c = gl[6]
                    elif v in (4, 5):
                        c = cw[4]
                    else:
                        c = gl[4]
                    cv.set(x, y, c)
    # Re-stroke front rim of blue tub around ice heap so tub reads super crisp!
    cv.hline(22, 34, 38, bl[5])
    cv.rect(23, 39, 33, 41, bl[3])
    cv.vline(22, 37, 42, bl[4])

    return cv.save("jp-j05-ice-machine-port.png")


# ---------------------------------------------------------------------------
# 10. jp-j05-auction-bell-board (48x32, 3x2, Form-Class B)
# ---------------------------------------------------------------------------

def gen_auction_bell_board() -> Path:
    cv = Canvas(48, 32)
    wd = R["wood"]
    cd = R["cedar"]
    kw = R["kawara"]
    md = R["midori"]
    cn = R["concrete"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    pk = R["pink"]
    wh = R["white"]
    st = R["steel"]
    ap = R["asphalt"]

    # --- Ground Contact Shadow (y=27..30) ---
    cv.rect(4, 28, 45, 30, ap[0])
    cv.hline(5, 44, 27, ap[1])

    # --- Class B Top Protective 5px-Deep 3/4 Slate/Timber Rain Hood (x=2..45, y=2..7) ---
    cv.box(2, 2, 45, 6, kw[1], kw[3])
    cv.hline(3, 44, 2, kw[5])
    cv.hline(3, 44, 3, kw[4])
    # Vertical corrugated tin/slate rib seams across 3/4 roof slope
    for rx in range(5, 44, 4):
        cv.vline(rx, 3, 5, kw[2])
        cv.vline(rx + 1, 3, 5, kw[5])
    # Crisp 1px cedar fascia trim (y=6) + 1px under-eave shadow (y=7)
    cv.hline(2, 45, 6, cd[5])
    cv.hline(3, 44, 7, wd[0])

    # --- Vertical Timber Support Posts & Heavy 3/4 Concrete Foot Blocks ---
    for px_x in (4, 33, 42):
        cv.vline(px_x, 7, 26, cd[4])
        cv.vline(px_x + 1, 7, 26, wd[2])
        # Concrete pier block base (3px wide x 4px tall with top highlight)
        cv.rect(px_x - 1, 25, px_x + 2, 28, cn[2])
        cv.hline(px_x - 1, px_x + 2, 25, cn[5])
        cv.hline(px_x - 1, px_x + 2, 28, cn[0])

    # --- Weathered Green Harbor Fish-Auction Price Chalkboard (x=6..32, y=8..22) ---
    # Slim 1px cedar bezel (Class B rule: flat chalkboard panel keeps realistic slim bezel!)
    cv.box(6, 8, 32, 22, wd[2], md[1])
    cv.hline(6, 32, 8, cd[4])
    # Chalk dust smudges on dark slate-green board
    cv.rect(8, 10, 30, 20, md[2])
    cv.rect(12, 13, 25, 18, md[1])

    # Chalked Market Price Table Grid (`本日相場`)
    cv.hline(8, 30, 11, md[5])       # header divider line
    cv.vline(16, 9, 20, md[4])       # species | price column divider
    cv.vline(25, 9, 20, md[4])       # price | status column divider

    # Header row (y=9..10): Red/pink & white chalk market header
    for hx in (9, 11, 13):
        cv.set(hx, 9, pk[4])
        cv.set(hx + 1, 10, wh[5])
    for hx in (18, 20, 22, 27, 29):
        cv.set(hx, 9, wh[5])

    # Row 1 (y=13): Prize Snapper (`タイ`) + yellow chalk price
    cv.hline(9, 11, 13, wh[6])
    cv.set(13, 13, wh[5])
    cv.hline(18, 23, 13, yl[5])      # bright yellow chalk price `1800`
    cv.set(20, 13, md[1])
    cv.hline(27, 29, 13, pk[4])      # red/pink `特` mark

    # Row 2 (y=16): Mackerel (`サバ`) + white chalk price
    cv.hline(9, 10, 16, wh[5])
    cv.hline(12, 14, 16, wh[6])
    cv.hline(18, 22, 16, wh[6])
    cv.set(19, 16, md[1])
    cv.hline(27, 28, 16, yl[4])

    # Row 3 (y=19): Squid (`イカ`) + white chalk price & orange stamp
    cv.set(9, 19, wh[6])
    cv.hline(11, 13, 19, wh[5])
    cv.hline(18, 23, 19, wh[5])
    cv.rect(27, 18, 29, 19, or_[4])

    # Class B Lower 3/4 Cedar Chalk-Tray Ledge (x=6..33, y=22..24) holding chalk & eraser
    cv.hline(6, 33, 22, cd[5])
    cv.hline(6, 33, 23, cd[3])
    cv.hline(6, 33, 24, wd[1])
    # Blackboard eraser + white/pink/yellow chalk bits on tray
    cv.rect(9, 21, 12, 22, or_[3])
    cv.hline(9, 12, 21, wh[5])
    cv.set(15, 22, wh[6])
    cv.set(17, 22, yl[5])
    cv.set(19, 22, pk[4])

    # --- Right Bay: Polished Brass Harbor Auction Bell (`セリ鐘`, x=35..42, y=8..25) ---
    # Iron hanging bracket under eave at x=38..39, y=8..10
    cv.rect(38, 8, 39, 10, st[2])
    cv.set(38, 9, st[5])

    # Flared Polished Brass Bell (x=36..41, y=10..17)
    cv.hline(38, 39, 10, yl[5])                  # brass crown loop
    cv.rect(37, 11, 40, 14, yl[4])               # upper bell dome
    cv.vline(37, 11, 14, yl[5])                  # sunlit left brass sheen
    cv.set(38, 12, wh[6])                        # crisp specular gleam!
    cv.vline(40, 11, 14, or_[2])                 # warm bronze shadow side
    cv.rect(36, 15, 41, 16, yl[4])               # flared lower bell skirt
    cv.hline(35, 42, 16, yl[5])                  # bright flared brass rim
    cv.hline(36, 41, 17, yl[0])                  # dark hollow bell underside
    cv.set(38, 18, or_[3])                       # brass clapper ball

    # Braided Red-and-White Cotton Auction Pull Rope hanging from clapper (x=38..39, y=19..24)
    for ry in range(19, 25):
        cv.set(38, ry, rd[4] if ry % 2 == 0 else wh[6])
        if ry in (20, 23):
            cv.set(39, ry, rd[2])

    # Small Wooden Auctioneer Crate / Megaphone Box at Base of Right Bay (x=35..41, y=23..28)
    cv.box(35, 23, 41, 28, wd[1], cd[3])
    cv.rect(36, 23, 40, 25, cd[5])               # 3px 3/4 crate top surface
    cv.hline(35, 41, 25, cd[6])                  # front top edge

    return cv.save("jp-j05-auction-bell-board.png")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder (with labels & 1x corner thumbnails)
# ---------------------------------------------------------------------------

ITEMS_META = [
    ("jp-j05-fish-market-stall", "4x3 (64x48) A | harbor fish-market stall (no person)"),
    ("jp-j05-dried-fish-rack", "3x2 (48x32) C | himono & squid drying rack"),
    ("jp-j05-squid-spinner-rk", "2x2 (32x32) C | rotating ika-mawashi squid dryer"),
    ("jp-j05-foam-fish-boxes", "2x2 (32x32) A | white styrofoam crates + fish on ice"),
    ("jp-j05-blue-fish-crates", "2x2 (32x32) A | blue/yellow baskets + white deck boots"),
    ("jp-j05-fish-net-mound", "3x2 (48x32) C | teal fishing nets + orange floats & ukidama"),
    ("jp-j05-octopus-traps-pile", "3x2 (48x32) C | terracotta takotsubo octopus pots + rope"),
    ("jp-j05-lobster-cages", "3x2 (48x32) A | stacked cylindrical crab cages + orange rope"),
    ("jp-j05-ice-machine-port", "3x3 (48x48) A | stainless-and-blue port ice dispenser"),
    ("jp-j05-auction-bell-board", "3x2 (48x32) B | harbor auction chalkboard + brass bell"),
]


def build_preview_4x(paths: list[Path]) -> Path:
    cols = 2
    rows = 5
    cell_w, cell_h = 440, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J05_B05 - Fish Market, Harbor Auction, Himono, Crates & Nets 10-Pack | 4x QA + 1x Thumb | fable-city.json",
        fill=(232, 236, 245, 255),
    )

    by_stem = {p.stem: p for p in paths}
    for idx, (stem, sub) in enumerate(ITEMS_META):
        p = by_stem[stem]
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        c, r = idx % cols, idx // cols
        x0 = c * cell_w
        y0 = hdr_h + r * cell_h

        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(36, 40, 52, 255),
            outline=(72, 80, 98, 255),
        )
        draw.text((x0 + 14, y0 + 12), f"{idx + 1}. {stem}", fill=(246, 224, 136, 255))
        draw.text((x0 + 14, y0 + 27), sub, fill=(172, 182, 202, 255))

        # 1x actual-size thumbnail box in top-right corner of cell
        thumb_pad = 6
        tx1 = x0 + cell_w - 14
        tx0 = tx1 - (w + thumb_pad * 2)
        ty0 = y0 + 12
        ty1 = ty0 + (h + thumb_pad * 2)
        draw.rectangle([tx0, ty0, tx1, ty1], fill=(26, 29, 38, 255), outline=(88, 98, 120, 255))
        sheet.alpha_composite(im, (tx0 + thumb_pad, ty0 + thumb_pad))
        draw.text((tx0, ty1 + 2), "1x", fill=(140, 150, 170, 255))

        # 4x checkerboard stage centered in lower cell area
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        sx = x0 + (cell_w - im4.width) // 2
        sy = y0 + 54 + ((cell_h - 66) - im4.height) // 2
        chk = 8
        for cy in range(0, im4.height, chk):
            for cx in range(0, im4.width, chk):
                tone = (48, 53, 68, 255) if ((cx // chk) + (cy // chk)) % 2 == 0 else (40, 44, 58, 255)
                draw.rectangle(
                    [
                        sx + cx,
                        sy + cy,
                        min(sx + im4.width - 1, sx + cx + chk - 1),
                        min(sy + im4.height - 1, sy + cy + chk - 1),
                    ],
                    fill=tone,
                )
        draw.rectangle([sx - 1, sy - 1, sx + im4.width, sy + im4.height], outline=(92, 102, 126, 255))
        sheet.alpha_composite(im4, (sx, sy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        gen_fish_market_stall,
        gen_dried_fish_rack,
        gen_squid_spinner_rk,
        gen_foam_fish_boxes,
        gen_blue_fish_crates,
        gen_fish_net_mound,
        gen_octopus_traps_pile,
        gen_lobster_cages,
        gen_ice_machine_port,
        gen_auction_bell_board,
    ]
    paths = [fn() for fn in builders]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} pieces in {PIECES_DIR}")
    print(f"Generated 4x QA sheet: {preview}")


if __name__ == "__main__":
    main()
