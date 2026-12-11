#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for SE05 batch se05_b02.

World: sengoku_edo
Collection: se05_kabuki_onsen_samurai_craft / Batch: se05_b02
Title: 도검 명장 공방·다도 정원·잉어 연못·분재·등롱 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (strictly locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down view, top-left daylight.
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
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Pixel-art canvas locked strictly to palette RGBA tuples."""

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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_serrated_needle_pad(
    c: Canvas,
    lobes: list[tuple[int, int, int, int]],
    shade_ramp: list[RGBA],
    accent_ramp: list[RGBA],
    *,
    clip_y_max: int = 62,
) -> None:
    """Sculpt clustered irregular multi-lobed serrated pine/maple foliage pads (ZERO smooth ovals).

    shade_ramp: [0=deep_pocket, 1=dark_shade, 2=mid_dark, 3=mid, 4=sunlit, 5=bright_tip]
    """
    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        pts: set[tuple[int, int]] = set()
        for dy in range(-ry - 2, ry + 3):
            for dx in range(-rx - 2, rx + 3):
                x, y = cx + dx, cy + dy
                if not (1 <= x <= c.w - 2 and 1 <= y <= clip_y_max):
                    continue
                # Jagged star-leaf / pine-tuft serrated modulation
                tooth = ((dx * 11 + dy * 13 + idx * 7) % 7) - 3
                notch = 0.19 * tooth - 0.10 * ((abs(dx * 5) + abs(dy * 3)) % 2)
                dist = (dx * dx) / max(1.0, float(rx * rx)) + (dy * dy) / max(1.0, float(ry * ry))
                if dist <= 1.0 + notch:
                    pts.add((x, y))
        # Explicit serrated needle/leaf spikes jutting asymmetrically around lobe perimeter
        spikes = [
            (-rx - 1, 0),
            (-rx - 2, 1) if rx >= 5 else (-rx - 1, 1),
            (-rx + 1, -ry - 1),
            (1, -ry - 1),
            (rx + 1, 0),
            (rx + 2, 1) if rx >= 5 else (rx + 1, 1),
            (rx - 1, ry + 1),
            (-rx + 1, ry + 1),
        ]
        for sdx, sdy in spikes:
            sx, sy = cx + sdx, cy + sdy
            if 1 <= sx <= c.w - 2 and 1 <= sy <= clip_y_max:
                pts.add((sx, sy))

        for x, y in pts:
            up = (x, y - 1) in pts
            dn = (x, y + 1) in pts
            lf = (x - 1, y) in pts
            rt_n = (x + 1, y) in pts
            light = (cx - x) * 0.8 + (cy - y) * 1.4
            tex = (x * 7 + y * 5 + idx) % 5

            if not dn and up:
                col = shade_ramp[0] if tex in (0, 2) else shade_ramp[1]
            elif not rt_n and y >= cy:
                col = shade_ramp[1]
            elif not up and x <= cx + 2:
                col = shade_ramp[5] if tex in (0, 3) else accent_ramp[4]
            elif not lf and y <= cy:
                col = shade_ramp[4] if tex != 2 else shade_ramp[5]
            elif light >= 1.8:
                col = shade_ramp[5] if tex == 0 else (accent_ramp[4] if tex == 2 else shade_ramp[4])
            elif light >= 0.2:
                col = shade_ramp[3] if tex != 1 else accent_ramp[3]
            elif light >= -1.2:
                col = shade_ramp[2] if tex != 3 else accent_ramp[2]
            else:
                col = shade_ramp[1] if tex != 0 else shade_ramp[0]
            c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. se-w05-crf-frg (3x3 = 48x48, Class B)
# Traditional Japanese swordsmith clay-brick charcoal tatara forge strung with sacred shimenawa rope & embers
# Forge embers & glowing red-hot blade steel painted AFTER outline_silhouette!
# ---------------------------------------------------------------------------
def make_crf_frg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fg = R["flagstone"]
    br = R["brick"]
    sl = R["soil"]
    kr = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]

    # Heavy Stone Hearth Foundation Plinth (x=4..35, y=35..44)
    c.rect(4, 36, 35, 44, st[2])
    for bx in range(4, 35, 6):
        c.vline(bx, 36, 44, fg[1])
    c.hline(4, 35, 36, st[4])

    # Clay-Brick Swordsmith Tatara Forge Body & Back Fire-Hood Wall (x=5..34, y=6..36)
    # Back clay chimney hood rising on top-left/center (x=7..31, y=5..22)
    for y in range(6, 23):
        for x in range(7, 32):
            course = (y - 6) // 3
            mortar_y = ((y - 6) % 3 == 0)
            mortar_x = ((x + (course % 2) * 3) % 6 == 0)
            if mortar_y or mortar_x:
                col = sl[1]
            else:
                col = br[4] if x < 18 else (br[3] if x < 26 else br[2])
            c.px(x, y, col)
    # 3/4 Top Clay Hood Coping Cap (x=6..32, y=4..6)
    c.rect(6, 4, 32, 6, sl[4])
    c.hline(6, 32, 4, sl[5])

    # Sacred Braided Straw *Shimenawa* Rope & White Zigzag *Shide* Paper Talismans strung across hood! (y=9..16)
    for x in range(6, 33):
        t = (x - 6) / 26.0
        ry = 10 + int(round(math.sin(t * math.pi) * 2.0))
        c.px(x, ry, yl[4] if x % 2 == 0 else ch[6])
        c.px(x, ry + 1, ch[4])
    # Four crisp white zigzag *Shide* lightning talismans hanging from shimenawa!
    for sx in (11, 16, 22, 27):
        t = (sx - 6) / 26.0
        sy = 12 + int(round(math.sin(t * math.pi) * 2.0))
        c.px(sx, sy, wh[6])
        c.px(sx - 1, sy + 1, wh[6])
        c.px(sx, sy + 2, wh[5])
        c.px(sx - 1, sy + 3, wh[6])

    # 3/4 Open Tatara Charcoal Trough Bed projecting forward from hood (x=5..34, y=22..36)
    c.rect(5, 22, 34, 29, sl[3])
    c.rect(5, 30, 34, 35, br[2])
    c.hline(5, 34, 22, sl[5])
    c.hline(5, 34, 30, br[4])
    # Deep black binchotan charcoal trough pit in center of 3/4 forge top (x=9..30, y=23..29)
    c.rect(9, 23, 30, 29, kr[1])
    for cx_c in range(10, 30, 2):
        c.px(cx_c, 24 + (cx_c % 3), kr[2])

    # Wooden Box Piston Bellows (*Fuigo*) & Smithing Hammer/Anvil Block on right side! (x=34..44, y=22..44)
    # Hinoki wooden box bellows feeding air pipe into right side of charcoal trough (x=35..43, y=22..33)
    c.rect(35, 22, 43, 25, cd[6])
    c.rect(35, 26, 43, 33, ch[5])
    c.frame(35, 22, 43, 33, wd[3])
    c.hline(33, 35, 27, kr[3])  # iron tuyere air pipe entering forge
    c.hline(41, 45, 24, cd[5])  # wooden push-pull piston T-handle!
    c.vline(45, 23, 25, wd[4])
    # Rectangular Japanese swordsmith iron block anvil (*Kanashiki*) on timber stump at front-right (x=36..43, y=35..44)
    c.rect(36, 38, 43, 44, wd[3])
    c.vline(36, 38, 44, cd[4])
    c.rect(37, 35, 42, 38, R["steel"][4])
    c.hline(37, 42, 35, R["steel"][6])

    c.shadow_under(4, 44, 44, 46, st[1])
    c.outline_silhouette(kr[0])

    # AFTER outline_silhouette: Incandescent Tatara Charcoal Embers, Forged Tamahagane Blade & Warm Upward Glow!
    ember_pts = [
        (13, 26, og[4]), (14, 25, og[5]), (15, 26, yl[5]), (16, 27, og[4]),
        (17, 25, yl[5]), (18, 26, og[5]), (19, 27, yl[5]), (20, 25, og[5]),
        (21, 26, yl[5]), (22, 26, og[5]), (23, 25, og[4]), (24, 27, og[4]),
        (15, 28, R["maple"][4]), (21, 28, R["maple"][4]),
    ]
    for ex, ey, ecol in ember_pts:
        c.px(ex, ey, ecol)
    # White-hot / orange-hot curved tamahagane katana billet resting in the heart of the coals + smith's iron tongs!
    c.line(15, 26, 25, 24, yl[5])
    c.px(25, 24, wh[6])
    c.line(25, 24, 31, 21, kr[4])  # long iron tongs gripping blade tang
    # Warm orange firelight reflected on bottom of hood wall & shide paper tips!
    c.hline(14, 24, 21, og[3])
    c.px(16, 17, og[5])
    c.px(22, 17, og[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w05-crf-kat (2x2 = 32x32, Class B)
# Polished black-and-gold lacquered katanakake stand displaying three curved samurai swords in ornate scabbards
# ---------------------------------------------------------------------------
def make_crf_kat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    nv = R["navy"]
    st = R["stone"]

    # 3/4 Lacquered Black-and-Gold *Katanakake* Base Sled Feet & Carved Lower Apron (x=5..26, y=22..29)
    # Left & right sleigh base feet receding in 3/4 depth
    c.poly([(5, 28), (9, 28), (11, 24), (7, 24)], kr[2])
    c.hline(5, 8, 28, kr[3])
    c.poly([(22, 28), (26, 28), (27, 24), (23, 24)], kr[1])
    # Carved lower modesty panel between uprights with gold *mon* family crest! (x=9..22, y=22..26)
    c.rect(9, 22, 22, 26, kr[1])
    c.hline(9, 22, 22, og[4])  # gold lacquer top molding
    c.rect(15, 23, 16, 25, yl[5])  # gold maki-e crest medallion!

    # Twin Upright Lacquered Notched Cradle Posts (x=8..9 and x=22..23, y=7..26)
    for ux, lit in ((8, kr[3]), (22, kr[2])):
        c.rect(ux, 7, ux + 1, 26, kr[1])
        c.vline(ux, 7, 26, lit)
        c.px(ux, 7, yl[5])  # gold finial cap

    def draw_katana_on_tier(y_base: int, x0: int, x1: int, saya_col: RGBA, saya_hi: RGBA, ito_col: RGBA) -> None:
        """Draw a graceful upward-curved samurai sword (edge up, hilt on left per Edo samurai etiquette!)."""
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            # Authentic gentle upward *sori* curve (lowest in middle, curving up toward kissaki tip & hilt)
            curve = int(round((1.0 - 4.0 * (t - 0.48) ** 2) * 1.6))
            sy = y_base + curve
            if x <= x0 + 5:
                # Diamond-wrapped silk *tsuka* hilt (alternating rayskin white & colored silk braid!)
                hcol = wh[6] if (x % 2 == 0) else ito_col
                c.px(x, sy, hcol)
                c.px(x, sy + 1, kr[2])
            elif x == x0 + 6:
                # Round golden brass *tsuba* handguard disc!
                c.vline(x, sy - 1, sy + 2, yl[5])
                c.px(x + 1, sy, og[4])  # copper habaki collar
            else:
                # Lacquered wooden *saya* scabbard with glossy top highlight
                c.px(x, sy, saya_hi)
                c.px(x, sy + 1, saya_col)
                # Ornamental *sageo* silk cord knot draped near scabbard mouth
                if x == x0 + 9:
                    c.px(x, sy + 2, og[4])
                    c.px(x, sy + 3, yl[4])

    # Tier 1 (Top, longest *Tachi* / *Katana* in vermilion-crimson lacquer scabbard, x=2..29, y=8)
    draw_katana_on_tier(8, 2, 29, mp[3], rd[4], kr[2])
    # Tier 2 (Middle, *Uchigatana* in glossy jet-kuro & gold speckled maki-e scabbard, x=3..28, y=13)
    draw_katana_on_tier(13, 3, 28, kr[1], kr[4], nv[3])
    c.px(17, 14, yl[4])
    c.px(21, 14, yl[4])
    # Tier 3 (Bottom, shorter *Wakizashi* companion blade in deep burgundy-gold scabbard, x=5..26, y=18)
    draw_katana_on_tier(18, 5, 26, mp[2], og[4], mp[4])

    c.shadow_under(5, 27, 28, 30, st[1])
    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 3. se-w05-crf-kil (3x3 = 48x48, Class B)
# Domed rustic clay Japanese pottery kiln glowing warm ember firebox beside stacked ceramic tea bowls
# Firebox embers & warm ground spill painted AFTER outline_silhouette!
# ---------------------------------------------------------------------------
def make_crf_kil() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fg = R["flagstone"]
    br = R["brick"]
    sl = R["soil"]
    dw = R["darkwood"]
    cd = R["cedar"]
    wd = R["wood"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]

    # Stone & tamped-earth kiln pad foundation (x=4..35, y=36..44)
    c.rect(4, 37, 35, 44, st[2])
    c.hline(4, 35, 37, st[4])

    # Rear upper stepped chamber & brick flue chimney of *Noborigama* climbing kiln (x=13..29, y=4..18)
    c.rect(19, 4, 24, 11, br[2])
    c.vline(19, 4, 11, br[4])
    c.hline(18, 25, 4, sl[4])  # chimney lip
    # Drifting pale wood-smoke puff rising from kiln flue (x=21..25, y=1..3)
    c.px(21, 2, cw[4])
    c.px(22, 1, wh[5])
    c.px(23, 2, cw[3])

    # Main Domed Rustic Clay & Brick Pottery Kiln Vault (cx=19.5, cy=25, x=5..34, y=10..38)
    for y in range(10, 38):
        dy = (y - 26.0) / 16.0
        half_w = 14.2 if y >= 26 else math.sqrt(max(0.0, 1.0 - dy * dy)) * 14.5
        xa = max(5, int(round(19.5 - half_w)))
        xb = min(34, int(round(19.5 + half_w)))
        for x in range(xa, xb + 1):
            rel_x = (x - xa) / max(1, xb - xa)
            rel_y = (y - 10) / 27.0
            # Clay-plastered upper dome transitioning to refractory firebrick lower courses!
            if y < 22:
                if rel_x < 0.35 and rel_y < 0.35:
                    col = sl[5]
                elif rel_x < 0.62:
                    col = sl[4] if (x + y) % 5 != 0 else br[4]
                else:
                    col = sl[3] if rel_x < 0.85 else sl[2]
            else:
                course = (y - 22) // 3
                is_seam = ((y - 22) % 3 == 0) or ((x + (course % 2) * 3) % 5 == 0)
                if is_seam:
                    col = sl[1]
                else:
                    col = br[4] if rel_x < 0.45 else (br[3] if rel_x < 0.78 else br[1])
            c.px(x, y, col)

    # Brick Spy-Hole Plug on Upper Dome + Arched Stone-Framed Stoking Firebox Mouth at Front! (x=13..25, y=26..38)
    c.rect(18, 17, 20, 19, sl[2])  # brick spy-port plug
    c.px(19, 18, og[4])            # tiny peep of inner kiln heat!
    # Stone Voussoir Arch around Firebox Mouth
    for y in range(26, 39):
        for x in range(13, 26):
            dx = (x - 19.0) / 6.0
            dy = (y - 33.0) / 7.0 if y < 33 else 0.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.58:
                    c.px(x, y, fg[3] if x < 19 else fg[1])  # stone arch ring
                else:
                    c.px(x, y, kr[0])  # firebox interior (embers added after outline!)

    # Bundle of Split Pine Firewood Logs stacked at front-left of kiln (x=3..11, y=36..44)
    for lx, ly in ((4, 41), (7, 41), (10, 41), (5, 39), (8, 39)):
        c.rect(lx, ly, lx + 2, ly + 2, wd[3])
        c.px(lx, ly, ch[6])  # cut pine log end-grain!

    # Right Side: Wooden Potter's Drying Board Rack stacked with Celadon (*Seiji*) & White Glazed Tea Bowls! (x=34..45, y=22..44)
    c.rect(35, 26, 36, 44, wd[3])
    c.rect(43, 26, 44, 44, dw[3])
    for sy in (29, 36, 42):
        c.rect(34, sy, 45, sy + 1, cd[5])
        # Stacked glazed celadon-teal & cream chawan tea bowls & tokuri vase on shelf!
        c.rect(36, sy - 2, 38, sy - 1, tl[4])
        c.px(36, sy - 2, tl[5])
        c.rect(40, sy - 2, 42, sy - 1, wh[5] if sy != 36 else gl[5])
        if sy == 29:
            c.rect(40, 24, 42, 28, tl[3])  # tall celadon bottle vase on top shelf!
            c.px(40, 25, tl[5])

    c.shadow_under(3, 45, 44, 46, st[1])
    c.outline_silhouette(kr[0], 0, 3, 47, 47)

    # AFTER outline_silhouette: Roaring Pottery Kiln Firebox Embers, Flame Tongues & Warm Apron Spill!
    for y in range(30, 38):
        for x in range(16, 23):
            dist_c = abs(x - 19) + max(0, 34 - y)
            if dist_c <= 2:
                fcol = yl[5]
            elif dist_c <= 4:
                fcol = og[5]
            else:
                fcol = og[3]
            c.px(x, y, fcol)
    c.px(19, 32, wh[6])  # white-hot kiln heart!
    c.hline(16, 22, 39, og[3])  # warm firelight spill onto stone hearth threshold
    c.hline(18, 20, 39, og[4])

    return c


# ---------------------------------------------------------------------------
# 4. se-w05-crf-bon (2x2 = 32x32, Class B)
# Carved dark-wood stand holding glazed stoneware tray with artistically gnarled miniature pine bonsai
# CRITICAL FOLIAGE RULE: Clustered irregular multi-lobed serrated pine-needle cloud pads — ZERO smooth ovals!
# ---------------------------------------------------------------------------
def make_crf_bon() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    tl = R["teal"]
    bl = R["blue"]
    ms = R["moss"]
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    st = R["stone"]
    kr = R["kuro"]

    # Carved Rosewood/Darkwood Bonsai Display Table (*Kasha* Stand) with scrolled cabriole legs (x=5..26, y=22..29)
    c.rect(5, 23, 26, 25, dw[4])
    c.hline(5, 26, 23, wd[5])
    # Curved scroll feet at left & right + open decorative apron cutout underneath
    c.rect(6, 25, 8, 29, dw[3])
    c.px(5, 28, dw[4])
    c.rect(23, 25, 25, 29, dw[2])
    c.px(26, 28, dw[3])
    c.hline(9, 22, 26, dw[2])  # open pierced stretcher bar

    # Shallow Rectangular Glazed Celadon-Blue Stoneware Bonsai Tray (*Suiban* / *Hachi*) (x=7..24, y=18..23)
    c.rect(7, 19, 24, 22, bl[2])
    c.hline(6, 25, 19, tl[5])  # flared sunlit glazed pot lip!
    c.vline(7, 19, 22, bl[4])
    c.px(9, 23, bl[1])         # tiny pot corner feet
    c.px(22, 23, bl[1])

    # Velvety Green Moss Mound (*Koke*) & Miniature Accent Viewing Stone (*Keiseki*) on Pot Soil (x=8..23, y=17..19)
    for x in range(8, 24):
        c.px(x, 18, ms[4] if x < 17 else ms[3])
        if 10 <= x <= 21:
            c.px(x, 17, ms[3] if x % 2 == 0 else fl[3])
    # Tiny dark river stone accent nestled on right moss slope
    c.rect(19, 16, 21, 18, st[3])
    c.px(19, 16, st[5])

    # Artistically S-Curved Gnarled Miniature Pine Trunk (*Moyogi* style) + Jin deadwood tip! (y=7..18)
    trunk_path = [
        (14, 18), (13, 17), (12, 16), (11, 15), (12, 14),
        (14, 13), (16, 12), (17, 11), (16, 10), (15, 8),
    ]
    for tx, ty in trunk_path:
        c.px(tx, ty, cd[4])
        c.px(tx + 1, ty, wd[3])
        c.px(tx + 2, ty, dw[3])
    # Sweeping lower left & right bonsai branches extending to hold cloud pads
    c.line(11, 14, 7, 13, wd[3])
    c.line(17, 12, 23, 12, dw[3])
    c.px(18, 9, cd[6])  # tiny bleached *jin* deadwood snag!

    # Four Distinct Layered Irregular Serrated Pine-Needle Cloud Pads (strictly non-oval jagged tufts!)
    pine_shade = [fl[0], fl[1], fl[2], fl[3], fl[4], gr[5]]
    pine_acc = [md[1], md[2], md[3], gr[3], gr[4], fl[5]]
    bonsai_pads = [
        (7, 12, 4, 2),   # lower-left cascading needle pad
        (23, 11, 4, 2),  # mid-right counter-balancing needle pad
        (12, 8, 4, 2),   # upper-left shoulder tuft
        (16, 5, 5, 2),   # asymmetric crowning apex pad!
    ]
    draw_serrated_needle_pad(c, bonsai_pads, pine_shade, pine_acc, clip_y_max=16)

    c.shadow_under(5, 26, 29, 30, st[1])
    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 5. se-w05-crf-shs (2x2 = 32x32, Class B)
# Mossy Japanese garden stone basin rigged with a rocking green bamboo shishi-odoshi water fountain
# ---------------------------------------------------------------------------
def make_crf_shs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    md = R["midori"]
    gr = R["green"]
    ch = R["cha"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    kr = R["kuro"]

    # Round Pebbled Drainage Bed & Striking Stone at right (x=4..28, y=21..28)
    for y in range(23, 28):
        for x in range(5, 28):
            if ((x - 16.5) / 11.5) ** 2 + ((y - 25.0) / 3.2) ** 2 <= 1.0:
                c.px(x, y, fg[2] if (x + y) % 2 == 0 else st[2])
    # Flat dark river striking rock (*ishi*) under right tail of rocking bamboo tube (x=22..27, y=22..26)
    c.ellipse(24.5, 24.0, 3.0, 2.0, fg[3])
    c.px(23, 23, st[5])

    # Carved Mossy Granite *Tsukubai* Crouching Water Basin on left-front (x=5..17, y=15..27)
    c.ellipse(11.0, 24.5, 6.0, 2.8, fg[1])
    for y in range(17, 25):
        for x in range(5, 18):
            if abs(x - 11.0) <= 5.8:
                scol = st[4] if x < 10 else (st[3] if x < 14 else fg[1])
                c.px(x, y, scol)
    # Moss cushion growing up shaded side of granite tsukubai!
    for mx, my in ((6, 22), (7, 23), (8, 24), (14, 23), (15, 22)):
        c.px(mx, my, ms[3] if (mx + my) % 2 == 0 else ms[4])
    # 3/4 Top Chiseled Granite Rim & Square/Round Water Hollow Inside Tsukubai
    c.ellipse(11.0, 17.0, 6.0, 2.8, st[5])
    c.rect(8, 16, 14, 18, tl[3])
    c.hline(9, 13, 17, gl[5])

    # Tall Vertical Bamboo Feed Pipe at back-left pouring water into rocking tube! (x=6..12, y=3..13)
    c.rect(6, 3, 8, 15, md[4])
    c.hline(6, 8, 6, md[6])
    c.hline(6, 8, 11, md[6])
    c.line(8, 6, 12, 8, gr[4])  # horizontal feed spout
    c.vline(12, 9, 12, gl[6])   # trickling stream filling rocking bamboo mouth!
    c.px(12, 11, wh[6])

    # Twin Upright Bamboo Pivot Posts bound with black palm-hemp twine (*Shuro-nawa*) at center (x=18..20, y=11..26)
    c.rect(18, 12, 20, 26, md[3])
    c.vline(18, 12, 26, md[5])
    c.rect(18, 15, 20, 17, kr[1])  # black hemp pivot lashing!

    # Diagonal Rocking Green Bamboo *Shishi-Odoshi* Tube tilted from upper-left mouth (11,12) to lower-right tail (26,21)!
    for step in range(16):
        rx = 11 + step
        ry = 12 + (step * 9) // 15
        is_node = step in (5, 11)
        c.px(rx, ry - 1, ch[6] if is_node else gr[5])
        c.px(rx, ry, gr[4] if not is_node else md[6])
        c.px(rx, ry + 1, md[2])
    # Diagonal bevel-cut open bamboo mouth catching water at upper-left (10..12, 11..13)
    c.px(11, 12, ch[7])
    c.px(12, 12, gl[6])
    # Splash droplets dripping from mouth into stone tsukubai basin below!
    c.px(11, 15, wh[6])
    c.px(11, 17, wh[6])

    c.shadow_under(5, 28, 27, 29, st[1])
    c.outline_silhouette(st[0])
    return c


# ---------------------------------------------------------------------------
# 6. se-w05-crf-koi (4x3 = 64x48, Class C)
# Natural stone-edged Edo garden pond teeming with bright orange-and-white koi carp & green lily pads
# ---------------------------------------------------------------------------
def make_crf_koi() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    gr = R["green"]
    og = R["orange"]
    mp = R["maple"]
    wh = R["white"]
    pk = R["pink"]
    yl = R["yellow"]
    kr = R["kuro"]

    # Asymmetrical Gourd-Shaped Traditional Edo Stroll-Garden Pond (*Chisen*) Basin (x=5..58, y=8..41)
    def koi_pond_dist(x: int, y: int) -> float:
        d_left = ((x - 21.0) / 16.5) ** 2 + ((y - 25.5) / 14.0) ** 2
        d_right = ((x - 43.0) / 15.0) ** 2 + ((y - 23.5) / 13.0) ** 2
        return min(d_left, d_right)

    for y in range(8, 43):
        for x in range(4, 60):
            d = koi_pond_dist(x, y)
            if d <= 0.78:
                # 3/4 north stone bank underwater shadow shelf -> deep sapphire center -> emerald-teal shallows
                if y <= 14:
                    wcol = gl[1]
                elif d <= 0.28:
                    wcol = gl[2] if (x + y) % 6 != 0 else gl[3]
                elif d <= 0.56:
                    wcol = gl[3] if (x * 3 + y) % 5 != 0 else tl[2]
                else:
                    wcol = tl[3]
                c.px(x, y, wcol)

    # Hand-Set Edo Garden Boulders (*Keiseki*) & Mossy River Rocks ringing the 3/4 Pond Perimeter!
    perimeter_rocks = [
        (8, 17, 4, 3), (13, 12, 5, 3), (21, 10, 5, 3), (29, 11, 4, 3),
        (36, 10, 5, 3), (44, 9, 5, 3), (52, 12, 4, 3), (56, 17, 4, 4),
        (57, 24, 4, 4), (54, 31, 4, 3), (47, 35, 5, 3), (39, 37, 5, 3),
        (31, 38, 4, 3), (23, 40, 5, 3), (15, 39, 5, 3), (9, 34, 4, 3),
        (6, 28, 4, 4), (6, 22, 3, 3),
    ]
    for rcx, rcy, rrx, rry in perimeter_rocks:
        for y in range(rcy - rry, rcy + rry + 1):
            for x in range(rcx - rrx, rcx + rrx + 1):
                nd = ((x - rcx) / max(1.0, float(rrx))) ** 2 + ((y - rcy) / max(1.0, float(rry))) ** 2
                if nd <= 1.0:
                    if nd >= 0.78:
                        scol = fg[1]
                    elif (x - rcx) + (y - rcy) <= -2:
                        scol = st[5]
                    elif (x - rcx) + (y - rcy) >= 2:
                        scol = st[2]
                    else:
                        scol = st[3] if (rcx + rcy) % 2 == 0 else fg[3]
                    c.px(x, y, scol)
        if (rcx * 3 + rcy) % 3 == 0:
            c.px(rcx - 1, rcy - 1, ms[4])
            c.px(rcx, rcy, ms[3])
            c.px(rcx + 1, rcy, fl[3])

    # Three Noble *Nishikigoi* Carp Swimming Gracefully with Distinct Kohaku/Sanke Markings & Fins!
    # Koi 1: Large Orange-and-White *Kohaku* Koi curving toward center-left (x=17..25, y=24..28)
    c.hline(18, 23, 26, wh[6])
    c.hline(19, 22, 25, og[4])
    c.px(20, 26, mp[4])  # crimson-red dorsal saddle marking!
    c.px(21, 26, og[4])
    c.px(17, 26, og[5])  # koi head
    c.px(19, 24, wh[5])  # pectoral fin
    c.px(19, 27, wh[5])
    c.px(24, 25, wh[6])  # forked tail fin
    c.px(24, 27, og[4])

    # Koi 2: Golden *Yamabuki Ogon* Koi swimming upward-right in east basin (x=38..43, y=20..25)
    c.line(39, 24, 42, 21, og[5])
    c.line(40, 24, 42, 22, yl[5])
    c.px(43, 20, yl[5])
    c.px(38, 25, wh[6])

    # Koi 3: Tri-color *Taisho Sanke* Koi (white, crimson, kuro spot) near center-north (x=27..33, y=18..20)
    c.hline(28, 32, 19, wh[6])
    c.px(29, 19, mp[4])
    c.px(31, 19, kr[1])
    c.px(27, 18, wh[5])
    c.px(27, 20, mp[4])

    # Subtle sparkling water ripple arcs around the swimming koi
    c.hline(16, 20, 29, gl[5])
    c.hline(39, 44, 26, gl[5])

    # Four Notched Green Lily Pads (*Hasu*) + Two Blooming Pink Water-Lily Blossoms!
    lily_pads = [(14, 21, True), (34, 29, False), (48, 23, True), (25, 33, False)]
    for lpx, lpy, has_flower in lily_pads:
        c.ellipse(lpx, lpy, 3.2, 2.0, gr[3])
        c.hline(lpx - 2, lpx + 1, lpy - 1, gr[4])
        c.px(lpx + 2, lpy, gl[3])  # V-notch cutout
        if has_flower:
            c.rect(lpx - 1, lpy - 2, lpx + 1, lpy - 1, pk[4])
            c.px(lpx, lpy - 2, pk[5])
            c.px(lpx, lpy - 1, yl[5])

    c.shadow_under(6, 57, 41, 44, st[1])
    c.outline_silhouette(st[0])
    return c


# ---------------------------------------------------------------------------
# 7. se-w05-crf-lnt (2x3 = 32x48, Class B)
# Wide-umbrella carved granite Japanese yukimi-doro snow-viewing stone garden lantern glowing warm candle
# Warm candle flame & stone window glow painted AFTER outline_silhouette!
# ---------------------------------------------------------------------------
def make_crf_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    kr = R["kuro"]

    # Three Curved Splayed Carved-Granite *Yukimi-Doro* Legs resting on garden ground (y=32..44)
    # Rear center leg (x=15..17, y=33..41)
    c.rect(15, 33, 17, 41, fg[1])
    # Front-left curved stone leg (x=6..13, y=32..44)
    c.poly([(11, 32), (14, 32), (9, 44), (6, 44)], st[4])
    c.line(6, 43, 11, 32, st[5])
    # Front-right curved stone leg (x=18..25, y=32..44)
    c.poly([(17, 32), (20, 32), (25, 44), (22, 44)], st[3])
    c.line(20, 32, 25, 43, fg[2])

    # Hexagonal Carved Granite Middle Platform (*Chudai*) supporting firebox (x=8..23, y=28..33)
    c.poly([(10, 28), (21, 28), (24, 31), (21, 33), (10, 33), (7, 31)], st[3])
    c.hline(10, 21, 28, st[5])
    c.hline(9, 22, 32, fg[1])

    # Hexagonal Carved Stone Light Chamber (*Hibukuro*) with Lattice Window Cutout (x=10..21, y=18..28)
    c.rect(10, 18, 21, 28, st[3])
    c.vline(10, 18, 28, st[5])
    c.vline(11, 18, 28, st[4])
    c.vline(20, 18, 28, fg[2])
    c.vline(21, 18, 28, fg[1])
    # Dark interior window opening (x=13..18, y=20..26) — glowing flame added AFTER outline!
    c.rect(13, 20, 18, 26, kr[1])

    # Wide Hexagonal Umbrella-Shaped Granite *Kasa* Snow-Viewing Roof with Upturned Scroll Tips! (x=3..28, y=8..19)
    c.poly([(15, 8), (16, 8), (28, 16), (25, 18), (6, 18), (3, 16)], st[4])
    # Sunlit left roof facets vs shaded right facets in crisp 3/4 granite planes
    c.poly([(15, 8), (15, 18), (6, 18), (3, 16)], st[5])
    c.poly([(16, 8), (28, 16), (25, 18), (16, 18)], st[3])
    c.hline(6, 25, 18, fg[1])  # underside eave shadow
    # Upturned *warabite* scroll tips at left & right roof eaves
    c.px(3, 15, st[6])
    c.px(28, 15, st[4])
    # Radial hexagonal rib ridges on umbrella stone roof
    c.line(15, 8, 9, 17, st[6])
    c.line(16, 8, 22, 17, fg[2])

    # Velvety Green Garden Moss Cushions growing naturally along shaded stone umbrella slope & leg!
    for mx, my in ((19, 13), (20, 14), (21, 14), (22, 15), (23, 16), (8, 16), (9, 16), (22, 41), (23, 42)):
        c.px(mx, my, ms[4] if (mx + my) % 2 == 0 else ms[3])

    # Carved Lotus-Bud Jewel Finial (*Hoju*) crowning apex of stone lantern (x=14..17, y=3..8)
    c.hline(13, 18, 8, st[5])  # lotus petal base ring (*ukebana*)
    c.rect(14, 5, 17, 7, st[4])
    c.vline(14, 5, 7, st[6])
    c.rect(15, 3, 16, 4, st[6])  # pointed jewel tip

    c.shadow_under(5, 11, 44, 46, st[1])
    c.shadow_under(20, 26, 44, 46, st[1])
    c.shadow_under(13, 19, 41, 43, st[1])
    c.outline_silhouette(st[0])

    # AFTER outline_silhouette: Warm Flickering Candle Flame inside Hibukuro + Golden Granite Rim Glow!
    c.rect(13, 21, 18, 25, og[3])
    c.rect(14, 21, 17, 25, og[5])
    c.vline(15, 22, 24, yl[5])
    c.px(15, 23, wh[6])  # bright candlewick flame core!
    # Stone lattice cross-mullion silhouettes & warm light spill onto chudai platform ledge!
    c.px(13, 20, og[2])
    c.px(18, 20, og[2])
    c.hline(13, 18, 27, og[4])
    c.hline(14, 17, 28, og[5])

    return c


# ---------------------------------------------------------------------------
# 8. se-w05-crf-tea (3x2 = 48x32, Class B)
# Traditional outdoor Japanese tea bench draped in crimson felt cloth with iron kettle & matcha whisk
# ---------------------------------------------------------------------------
def make_crf_tea() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    gr = R["green"]
    wh = R["white"]
    pk = R["pink"]
    kr = R["kuro"]
    st = R["stone"]

    # Six Sturdy Dark-Timber Bench Legs + Stretcher Rails visible beneath crimson felt overhang (y=21..29)
    for lx in (6, 23, 40):
        c.rect(lx, 21, lx + 2, 28, dw[3])
        c.vline(lx, 21, 28, wd[4])
    c.hline(7, 41, 25, dw[2])

    # 3/4 Wooden *Shogi* Tea Bench Top Deck covered entirely in Rich Crimson Wool Felt (*Himousen*)! (x=4..43, y=9..22)
    # 3/4 Top crimson felt plane (y=9..16)
    for y in range(9, 17):
        for x in range(4, 44):
            if (x + y * 3) % 7 == 0:
                col = rd[4]
            elif x < 30 and y < 14:
                col = rd[3]
            else:
                col = mp[4]
            c.px(x, y, col)
    # Crisp front overhanging crimson felt drape skirt (y=17..22) with gold brocade corner weights!
    for y in range(17, 23):
        for x in range(4, 44):
            col = mp[1] if y == 22 else (mp[3] if x < 28 else mp[2])
            c.px(x, y, col)
    c.hline(4, 43, 16, rd[4])  # sunlit front bench crease
    # Gold silk cord corner tassels/weights at bottom corners of crimson cloth
    c.rect(5, 20, 6, 22, yl[4])
    c.rect(41, 20, 42, 22, yl[4])

    # Left Bench Top: Black-Lacquer Tea Tray (*Bon*) holding Frothy Matcha *Chawan*, *Chasen* Whisk & Wagashi! (x=8..25, y=8..15)
    c.rect(8, 10, 24, 15, kr[1])
    c.frame(8, 10, 24, 15, ch[5])
    # Black Raku ceramic *Chawan* bowl filled with vibrant frothy jade-green matcha! (x=10..14, y=9..13)
    c.rect(10, 10, 14, 13, kr[2])
    c.hline(11, 13, 10, gr[5])
    c.hline(11, 13, 11, gr[4])
    # Golden-bamboo *Chasen* matcha whisk standing upright beside bowl! (x=16..18, y=8..12)
    c.rect(16, 8, 18, 10, yl[5])   # fine split bamboo whisk tines
    c.rect(16, 11, 17, 12, ch[6])  # bamboo handle base
    # Small white porcelain dish with sakura-pink & white *Nerikiri* wagashi sweet! (x=19..22, y=11..13)
    c.rect(19, 12, 22, 13, wh[5])
    c.px(20, 11, pk[4])
    c.px(21, 11, wh[6])

    # Right Bench Top: Cast-Iron Portable Tea Brazier (*Furo*) & *Tetsubin* Iron Kettle + Folded Silk *Fukusa* (x=29..39)
    # Ceramic brazier base + iron kettle body
    c.rect(30, 11, 35, 14, dw[3])
    c.ellipse(32.5, 9.5, 3.0, 2.2, kr[3])
    c.px(31, 8, kr[5])           # iron lid specular
    c.px(32, 7, og[4])           # bronze lid knob
    c.hline(30, 35, 6, kr[3])    # arched iron kettle handle
    c.vline(30, 7, 9, kr[2])
    c.vline(35, 7, 9, kr[2])
    # Gentle white steam wisp rising from kettle spout (x=28, y=6..8)
    c.px(29, 9, kr[3])
    c.px(28, 7, wh[6])
    c.px(27, 5, R["coolwhite"][4])

    # Round braided-straw floor cushion (*Enza*) tucked neatly on ground in front-left (x=11..18, y=26..29)
    c.ellipse(14.5, 27.5, 3.8, 1.5, yl[3])
    c.hline(12, 17, 27, yl[4])

    c.shadow_under(5, 42, 28, 30, st[1])
    c.outline_silhouette(kr[0], 0, 5, 47, 31)
    return c


# ---------------------------------------------------------------------------
# 9. se-w05-crf-map (4x4 = 64x64, Class C)
# Graceful curved Japanese crimson autumn maple tree with layered irregular serrated scarlet foliage pads
# CRITICAL FOLIAGE RULE: Layered irregular multi-lobed serrated foliage pads — ZERO smooth ovals!
# ---------------------------------------------------------------------------
def make_crf_map() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ms = R["moss"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    br = R["brick"]
    st = R["stone"]

    # Dappled garden ground shadow + mossy root-mound stone at base of Edo Momiji maple (y=53..61)
    c.ellipse(31.0, 58.0, 16.0, 3.0, st[1])
    # Garden viewing boulder nestled beside maple roots on right (x=36..44, y=52..58)
    c.ellipse(40.0, 55.5, 4.2, 2.6, st[3])
    c.hline(38, 41, 54, st[5])
    c.px(39, 55, ms[4])
    c.px(40, 56, ms[3])

    # Gracefully S-Curved Pruned Edo Garden Maple Trunk & Tiered Horizontal Boughs! (y=20..59)
    # Flared mossy surface roots (*Nebari*) at x=21..37, y=54..59
    c.poly([(26, 53), (30, 53), (23, 59), (20, 58)], wd[3])
    c.poly([(30, 53), (34, 53), (38, 58), (35, 59)], dw[3])
    c.px(26, 56, ms[3])
    c.px(27, 57, ms[4])

    # Sweeping S-curved main maple trunk rising from base (29,55) -> curving left (25,42) -> right (32,29)
    for y in range(27, 56):
        t = (55 - y) / 28.0
        cx_t = 29.5 - math.sin(t * math.pi * 1.35) * 4.2
        half_t = 3.2 - t * 1.4
        xa = int(round(cx_t - half_t))
        xb = int(round(cx_t + half_t))
        for x in range(xa, xb + 1):
            rel = (x - xa) / max(1, xb - xa)
            if rel < 0.3:
                bcol = cd[4]
            elif rel < 0.68:
                bcol = wd[3]
            else:
                bcol = dw[2]
            c.px(x, y, bcol)

    # Graceful Tiered Horizontal Maple Branches reaching outward into distinct foliage cloud pads
    # (Leaves airy negative-space branch windows so pruned Japanese garden architecture shines!)
    branches = [
        (26, 42, 13, 34),   # lower-left sweeping bough
        (28, 39, 49, 34),   # lower-right long counter-bough
        (28, 32, 14, 22),   # mid-left bough
        (31, 30, 48, 22),   # mid-right bough
        (31, 27, 23, 14),   # upper-left crown fork
        (32, 27, 38, 13),   # upper-right crown fork
    ]
    for x0, y0, x1, y1 in branches:
        c.line(x0, y0, x1, y1, wd[3])
        c.line(x0, y0 + 1, x1, y1 + 1, dw[3])

    # Layered Irregular Multi-Lobed Serrated Scarlet, Crimson & Persimmon Maple Foliage Pads!
    # Ramp: deep burgundy shadow -> rich scarlet -> vivid crimson -> sunlit persimmon-gold star leaf tips!
    maple_shade = [mp[0], mp[1], mp[2], mp[3], mp[4], og[4]]
    maple_acc = [rd[0], rd[1], rd[2], rd[3], br[5], og[5]]

    maple_pads = [
        # Lower-left tiered foliage pad (2 overlapping irregular jagged clusters)
        (10, 33, 6, 3),
        (17, 35, 6, 3),
        # Lower-right sweeping foliage pad
        (45, 34, 7, 3),
        (53, 33, 6, 3),
        # Mid-left tiered cloud pad (separated vertically from lower-left by airy branch gap!)
        (11, 22, 6, 4),
        (19, 23, 7, 4),
        # Mid-right tiered cloud pad
        (43, 22, 7, 4),
        (51, 21, 6, 3),
        # Center-heart dappled bough cluster
        (31, 25, 7, 4),
        # Upper-crown asymmetric scarlet canopy tufts!
        (19, 13, 7, 4),
        (41, 13, 7, 4),
        (29, 9, 8, 5),
        (34, 15, 6, 4),
    ]
    draw_serrated_needle_pad(c, maple_pads, maple_shade, maple_acc, clip_y_max=40)

    # Re-expose crisp dark branch joints peeking through airy gaps between the scarlet foliage tiers!
    c.line(22, 37, 25, 39, dw[3])
    c.line(33, 35, 38, 34, dw[3])
    c.line(23, 28, 27, 30, wd[3])

    # Scattered Fallen 5-Point Star Scarlet & Amber Maple Leaves drifting onto ground around roots!
    fallen_leaves = [
        (14, 57, mp[4]), (18, 59, og[4]), (24, 60, rd[3]),
        (34, 60, mp[4]), (43, 59, og[4]), (48, 57, mp[3]), (16, 46, rd[4]), (47, 43, og[4]),
    ]
    for fx, fy, fcol in fallen_leaves:
        c.px(fx, fy, fcol)
        c.px(fx + 1, fy, mp[2])
        c.px(fx, fy - 1, og[5] if fcol == og[4] else rd[4])

    c.outline_silhouette(mp[0], 0, 0, 63, 41)
    c.outline_silhouette(dw[0], 17, 39, 46, 62)
    return c


# ---------------------------------------------------------------------------
# 10. se-w05-crf-rkd (3x2 = 48x32, Class B, decal: true)
# Flat raked white-gravel Japanese zen karesansui wave pattern surrounding two small mossy stones
# Flat walkable ground decal: low-contrast raked white Shirakawa gravel waves + 2 mossy rocks!
# ---------------------------------------------------------------------------
def make_crf_rkd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    kn = R["kinari"]
    st = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]

    # Two asymmetric zen stone island centers (*Iwakura*) inside 48x32 patch
    s1 = (16.0, 15.0, 4.4, 3.2)  # main tortoisestone left-center
    s2 = (33.5, 18.5, 3.2, 2.3)  # companion stone right-lower

    # Flush weathered granite edging stones bordering the flat raked white-sand bed (x=3..44, y=4..27)
    x0, y0, x1, y1 = 3, 4, 44, 27
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            # Low-contrast flush cut-granite edging border (2px wide)
            if x in (x0, x0 + 1, x1 - 1, x1) or y in (y0, y0 + 1, y1 - 1, y1):
                seam = (x % 7 == 0) or (y % 6 == 0)
                bcol = st[3] if seam else (st[5] if (x == x0 or y == y0) else st[4])
                c.px(x, y, bcol)
                continue

            # Compute concentric ripple rings around the 2 stones merging smoothly into sinusoidal ocean waves!
            d1 = math.hypot((x - s1[0]) * 0.85, (y - s1[1]) * 1.18)
            d2 = math.hypot((x - s2[0]) * 0.85, (y - s2[1]) * 1.18)
            if d1 <= 9.2:
                wave_val = d1
            elif d2 <= 7.4:
                wave_val = d2
            else:
                # Gently undulating horizontal *Seigaiha* / ocean-wave raked gravel furrows
                wave_val = y + math.sin(x * 0.28) * 1.4

            furrow = int(round(wave_val)) % 3
            pebble = (x * 5 + y * 3) % 4
            # Keep raked white Shirakawa gravel strictly soft low-contrast (`wh[4..6]`, `cw[3..5]`, `kn[3..5]`)!
            if furrow == 0:
                col = wh[6] if pebble != 0 else cw[5]   # sunlit raked gravel crest
            elif furrow == 1:
                col = kn[4] if pebble in (0, 2) else wh[4]  # mid-slope fine white pebble
            else:
                col = cw[3] if pebble != 1 else kn[3]   # gentle raked trough shadow
            c.px(x, y, col)

    # Paint the two mossy dark zen garden rocks rising crisply from concentric moss collars!
    for scx, scy, srx, sry in (s1, s2):
        # Soft green moss skirt collar encircling stone base where raked sand meets rock
        c.ellipse(scx, scy + 0.6, srx + 1.0, sry + 0.8, ms[3])
        c.ellipse(scx - 0.4, scy + 0.3, srx + 0.8, sry + 0.6, ms[4])
        # Angular faceted dark mountain stone body
        for y in range(int(scy - sry - 1), int(scy + sry + 2)):
            for x in range(int(scx - srx - 1), int(scx + srx + 2)):
                nd = ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2
                if nd <= 1.0:
                    if nd >= 0.75:
                        rcol = fg[1]
                    elif (x - scx) + (y - scy) <= -1.2:
                        rcol = fg[4]
                    elif (x - scx) + (y - scy) >= 1.5:
                        rcol = fg[1]
                    else:
                        rcol = fg[2] if (x + y) % 2 == 0 else fg[3]
                    c.px(x, y, rcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w05-crf-frg", 3, 3, "Class B", make_crf_frg),
    ("se-w05-crf-kat", 2, 2, "Class B", make_crf_kat),
    ("se-w05-crf-kil", 3, 3, "Class B", make_crf_kil),
    ("se-w05-crf-bon", 2, 2, "Class B", make_crf_bon),
    ("se-w05-crf-shs", 2, 2, "Class B", make_crf_shs),
    ("se-w05-crf-koi", 4, 3, "Class C", make_crf_koi),
    ("se-w05-crf-lnt", 2, 3, "Class B", make_crf_lnt),
    ("se-w05-crf-tea", 3, 2, "Class B", make_crf_tea),
    ("se-w05-crf-map", 4, 4, "Class C", make_crf_map),
    ("se-w05-crf-rkd", 3, 2, "Class B (decal)", make_crf_rkd),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SE05 Kabuki, Onsen & Samurai Craft - Batch se05_b02 Swordsmith, Kiln & Tea Garden (4x QA + 1x | sengoku-edo.json)",
        fill=(242, 236, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 42, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 53, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 102, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 38, 52, 255), outline=(112, 102, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w05-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(176, 168, 188, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("se05_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
