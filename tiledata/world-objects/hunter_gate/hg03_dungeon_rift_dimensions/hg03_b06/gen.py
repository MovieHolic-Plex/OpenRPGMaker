#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b06.

World: hunter_gate
Wave: hg03_dungeon_rift_dimensions / Batch: hg03_b06
Title: 오크 성채·하이오크 야영 던전 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             top-left directional lighting; Class D decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def polygon(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x_int)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        h, w = self.h, self.w
        snap = self.buf[:, :, 3].copy()
        for y in range(h):
            for x in range(w):
                if snap[y, x] == 0:
                    continue
                if (
                    x == 0
                    or x == w - 1
                    or y == 0
                    or y == h - 1
                    or snap[y - 1, x] == 0
                    or snap[y + 1, x] == 0
                    or snap[y, x - 1] == 0
                    or snap[y, x + 1] == 0
                ):
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Timber log & hide helpers
# ---------------------------------------------------------------------------
def draw_sharpened_log(c: Canvas, x0: int, w: int, y_tip: int, y_bot: int) -> None:
    """Draw a vertical rough-hewn 3/4 sharpened timber log post."""
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]

    x1 = x0 + w - 1
    mid = x0 + w // 2
    y_shoulder = y_tip + 6

    # Conical 3/4 sharpened pale sapwood tip (visible shaved bevel planes!)
    c.polygon([(mid, y_tip), (x1, y_shoulder), (x0, y_shoulder)], dw[0])
    c.polygon([(mid, y_tip + 1), (mid, y_shoulder), (x0 + 1, y_shoulder)], cha[7])
    c.polygon([(mid + 1, y_tip + 2), (x1 - 1, y_shoulder), (mid, y_shoulder)], ced[4])
    c.hline(x0 + 1, x1 - 1, y_shoulder, cha[5])

    # Cylindrical rough bark log shaft
    for y in range(y_shoulder + 1, y_bot + 1):
        c.px(x0, y, dw[0])
        c.px(x1, y, dw[0])
        for x in range(x0 + 1, x1):
            rel = (x - x0) / max(1, w - 1)
            if rel < 0.35:
                col = cha[5] if (y + x) % 7 != 0 else cha[4]
            elif rel < 0.65:
                col = cha[3] if (y * 3 + x) % 9 != 0 else wod[3]
            else:
                col = wod[2] if y % 5 != 0 else dw[2]
            c.px(x, y, col)
    c.hline(x0, x1, y_bot, dw[0])


# ---------------------------------------------------------------------------
# 1. hg-w03-orc-pal — 64x48 (4x3, Class A)
# 가시 목책 오크 방벽
# ---------------------------------------------------------------------------
def make_orc_pal() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    crm = R["cream"]

    c.shadow_under(3, 61, 43, 46, dw[0])

    # Row of 9 staggered sharpened heavy timber logs across x=4..59
    log_tips = [8, 5, 7, 3, 6, 4, 8, 5, 7]
    for i, yt in enumerate(log_tips):
        draw_sharpened_log(c, 4 + i * 6, 7, yt, 43)

    # Upper & lower heavy riveted black-iron binding straps + rope lashings
    for by in (17, 32):
        c.outline_rect(3, by, 60, by + 3, kur[0])
        c.hline(4, 59, by + 1, stl[4])
        c.hline(4, 59, by + 2, kur[2])
        for rx in range(7, 58, 6):
            c.px(rx, by + 1, ibu[6])
            # Rope X-lashing over log joints
            c.line(rx + 2, by, rx + 4, by + 3, cha[6])
            c.line(rx + 4, by, rx + 2, by + 3, cha[5])

    # Crimson orc war-hide & tusk shield hung on center of palisade (x=25..38, y=18..33)
    c.polygon([(26, 19), (37, 19), (39, 25), (32, 33), (31, 33), (24, 25)], dw[0])
    c.polygon([(27, 20), (36, 20), (37, 25), (32, 31), (31, 31), (26, 25)], red[2])
    c.hline(27, 35, 20, red[4])
    # Curved bone tusks & iron boss on shield
    c.rect(30, 24, 33, 27, ibu[6])
    c.px(31, 25, stl[6])
    c.line(25, 22, 22, 18, crm[6])
    c.line(38, 22, 41, 18, crm[5])

    # Forward-jutting iron-tipped defense spikes angled out along the base (y=36..45)
    for sx in (10, 22, 41, 53):
        c.polygon([(sx - 2, 44), (sx + 2, 44), (sx + 1, 36), (sx - 1, 36)], kur[0])
        c.vline(sx, 37, 43, cha[5])
        c.vline(sx - 1, 36, 38, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-orc-tnt — 64x48 (4x3, Class A)
# 오크 주술사·군주 군막
# ---------------------------------------------------------------------------
def make_orc_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    crm = R["cream"]
    org = R["orange"]
    stl = R["steel"]

    c.shadow_under(4, 60, 42, 45, dw[0])

    # Crossing ridge poles jutting above tent peak (x=26..37, y=1..9)
    c.line(26, 2, 36, 10, cha[6])
    c.line(37, 2, 27, 10, cha[5])
    c.line(20, 6, 25, 12, cha[6])
    c.line(43, 6, 38, 12, cha[4])

    # Broad 3/4 Conical Crimson-and-Hide War Pavilion Dome (x=4..59, y=8..43)
    tent_pts = [
        (25, 8), (38, 8), (52, 18), (59, 30),
        (58, 42), (45, 44), (18, 44), (5, 42), (4, 30), (11, 18),
    ]
    c.polygon(tent_pts, dw[0])

    # Fill 3/4 hide canopy panels (sunlit left crimson/tan hides, shaded right crimson/brown hides)
    for y in range(9, 43):
        for x in range(5, 59):
            if c.get_a(x, y) == 0:
                continue
            # Alternate stitched hide gore panels radiating from apex (31.5, 8)
            ang_slot = int(((x - 31.5) / max(4.0, (y - 5) * 0.85) + 2.0) * 2.0)
            is_crimson = ang_slot % 2 == 0
            if x < 24:
                col = red[3] if is_crimson else cha[5]
                if y < 20:
                    col = red[4] if is_crimson else cha[6]
            elif x < 40:
                col = red[2] if is_crimson else ced[3]
            else:
                col = mpl[2] if is_crimson else brk[1]
            # Coarse leather stitch marks along panel seams
            if (x + y // 2) % 9 == 0:
                col = dw[2]
            c.px(x, y, col)

    # Visible 3/4 Iron-Ringed Smoke Vent Collar at Summit (cx=31.5, cy=10, rx=7, ry=2.8)
    c.ellipse(31.5, 10.0, 7.2, 2.8, dw[0])
    c.ellipse(31.5, 10.0, 6.0, 2.0, stl[4])
    c.ellipse(31.5, 10.2, 4.2, 1.2, mpl[1])
    c.hline(28, 34, 9, org[3])  # warm hearth glow inside vent

    # Grand Tusk-Framed Entrance Archway in Front Center (x=22..41, y=22..44)
    c.polygon([(26, 22), (37, 22), (41, 43), (22, 43)], dw[0])
    # Warm fire-lit dark tent interior
    c.polygon([(28, 25), (35, 25), (38, 43), (25, 43)], mpl[0])
    c.ellipse(31.5, 40.0, 4.5, 2.2, mpl[3])
    c.ellipse(31.5, 40.5, 2.8, 1.3, org[4])
    c.hline(30, 33, 40, org[5])
    # Tied-back crimson hide door flaps on left & right of doorway
    c.polygon([(23, 24), (28, 24), (25, 43), (22, 43)], red[4])
    c.polygon([(35, 24), (40, 24), (41, 43), (38, 43)], red[2])

    # Giant Curved Ivory Monster Tusks framing the entrance & tent shoulders!
    for sign, bx in ((-1, 22), (1, 41)):
        for k in range(11):
            tx = bx + sign * (k // 2 + 1)
            ty = 34 - k
            c.px(tx, ty, crm[6] if sign < 0 else crm[5])
            c.px(tx, ty + 1, crm[4])
    # Side iron spikes & mini crimson pennants on tent stakes
    for px_stake in (7, 56):
        c.vline(px_stake, 23, 43, cha[5])
        c.polygon([(px_stake, 23), (px_stake + (4 if px_stake < 30 else -4), 26), (px_stake, 29)], red[3])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-orc-pot — 48x32 (3x2, Class B)
# 대형 무쇠 전쟁 솥 화덕
# ---------------------------------------------------------------------------
def make_orc_pot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dw = R["darkwood"]
    cha = R["cha"]
    stn = R["stone"]
    org = R["orange"]
    mpl = R["maple"]
    aka = R["aka"]
    crm = R["cream"]
    wht = R["white"]

    c.shadow_under(4, 45, 28, 30, kur[0])

    # Ring of fire-blackened hearth stones & glowing orange coal bed (x=8..39, y=21..29)
    c.ellipse(23.5, 25.5, 15.0, 3.8, kur[0])
    c.ellipse(23.5, 25.0, 12.5, 2.8, mpl[3])
    c.ellipse(23.5, 25.0, 9.5, 2.0, org[4])
    c.hline(18, 29, 25, org[5])
    # Individual hearth cobbles along front ring
    for sx in (10, 15, 21, 27, 33, 37):
        c.rect(sx, 25, sx + 3, 28, kur[0])
        c.rect(sx + 1, 26, sx + 2, 27, stn[2] if sx > 23 else stn[3])
        c.px(sx + 1, 25, org[4])

    # Heavy Iron-and-Timber A-Frame Tripod Supports on Left (x=4..11) & Right (x=36..43)
    c.line(5, 28, 10, 5, cha[5])
    c.line(6, 28, 11, 5, dw[2])
    c.line(13, 27, 10, 6, cha[3])
    c.line(42, 28, 37, 5, cha[4])
    c.line(41, 28, 36, 5, dw[2])
    c.line(34, 27, 37, 6, dw[1])
    # Iron crossbar pole across top (x=8..39, y=5..6)
    c.hline(8, 39, 5, ibu[6])
    c.hline(8, 39, 6, kur[1])
    # Iron suspension hook & chain at x=23..24
    c.vline(23, 6, 10, ibu[5])
    c.vline(24, 6, 10, kur[1])

    # Oversized Blackened Cast-Iron Cauldron Belly (x=12..35, y=10..25)
    c.ellipse(23.5, 18.0, 11.5, 7.5, kur[0])
    for y in range(12, 25):
        for x in range(13, 35):
            dx = (x - 23.5) / 10.8
            dy = (y - 18.0) / 6.8
            if dx * dx + dy * dy <= 1.0:
                if dx < -0.45:
                    col = stl[4]
                elif dx < 0.0:
                    col = stl[3] if y < 21 else mpl[3]
                elif dx < 0.45:
                    col = kur[2] if y < 21 else mpl[2]
                else:
                    col = kur[1]
                # Warm firelight under-glow on cauldron bottom!
                if y >= 22 and abs(dx) < 0.65:
                    col = org[3] if y == 23 else mpl[3]
                c.px(x, y, col)

    # Heavy forged iron carry rings on cauldron sides
    c.outline_rect(10, 15, 12, 18, stl[4])
    c.outline_rect(35, 15, 37, 18, kur[3])

    # 3/4 Open Top Cauldron Mouth Rim + Bubbling Red-Orange Meat Stew! (cx=23.5, cy=11.5)
    c.ellipse(23.5, 11.5, 10.5, 3.6, kur[0])
    c.ellipse(23.5, 11.5, 9.3, 2.7, stl[4])
    c.ellipse(23.5, 11.7, 8.0, 2.0, mpl[4])
    c.ellipse(23.0, 11.7, 5.8, 1.4, org[4])
    # Stew bubbles & giant beast marrow bone sticking out of stew!
    c.px(20, 11, org[5])
    c.px(25, 12, aka[7])
    c.line(27, 11, 31, 7, crm[6])
    c.line(28, 11, 32, 7, crm[4])
    c.px(32, 6, wht[6])
    c.px(31, 6, crm[5])
    # Front iron lip specular
    c.hline(17, 27, 14, ibu[6])

    c.outline_silhouette(kur[0])
    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-orc-twr — 48x64 (3x4, Class A)
# 거친 목재 오크 감시탑
# ---------------------------------------------------------------------------
def make_orc_twr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    red = R["red"]
    org = R["orange"]

    c.shadow_under(5, 44, 59, 62, dw[0])

    # Back two timber support legs (darker for clear depth separation, y=24..58)
    for bx0, bx1 in ((12, 15), (32, 35)):
        c.rect(bx0, 24, bx1, 57, dw[1])
        c.vline(bx0 + 1, 24, 57, wod[2])

    # Diagonal cross-bracing timbers across tower frame (y=28..56)
    c.line(9, 28, 38, 55, wod[3])
    c.line(9, 29, 38, 56, dw[1])
    c.line(38, 28, 9, 55, wod[2])
    c.line(38, 29, 9, 56, dw[1])

    # Front two heavy angled rough-timber support legs (y=24..60)
    for lx_top, lx_bot in ((9, 6), (35, 38)):
        for y in range(25, 61):
            t = (y - 25) / 35.0
            cx = int(round(lx_top * (1.0 - t) + lx_bot * t))
            c.px(cx, y, dw[0])
            c.px(cx + 1, y, cha[5])
            c.px(cx + 2, y, cha[4])
            c.px(cx + 3, y, wod[2])
            c.px(cx + 4, y, dw[0])
        # Rope bindings at mid-height
        ry = 41
        rx_m = int(round((lx_top + lx_bot) / 2))
        c.hline(rx_m, rx_m + 4, ry, cha[6])
        c.hline(rx_m, rx_m + 4, ry + 1, cha[4])

    # Crude Wooden Climbing Ladder leaning up front-center-left (x=17..24, y=26..60)
    c.vline(17, 26, 60, cha[6])
    c.vline(18, 26, 60, dw[1])
    c.vline(23, 26, 60, cha[5])
    c.vline(24, 26, 60, dw[1])
    for rung_y in range(30, 59, 5):
        c.hline(18, 23, rung_y, cha[6])
        c.hline(18, 23, rung_y + 1, dw[1])

    # --- Broad 3/4 Planked Watchtower Platform Deck (x=5..42, y=13..26) ---
    c.outline_rect(5, 13, 42, 26, dw[0])
    # Visible 3/4 wooden floor deck plane inside parapet (x=6..41, y=14..21)
    for y in range(14, 22):
        col = flw[4] if y % 3 != 0 else wod[2]
        c.hline(6, 41, y, col)
    c.hline(6, 41, 14, cha[6])

    # Back parapet rail posts along top of 3/4 deck (y=6..14)
    for px_b in range(7, 41, 5):
        draw_sharpened_log(c, px_b, 4, 6, 14)

    # Front notched palisade parapet wall across deck front (y=17..27)
    for i, px_f in enumerate(range(5, 41, 5)):
        # Leave ladder entry gap at x=18..23!
        if 17 <= px_f <= 21:
            continue
        draw_sharpened_log(c, px_f, 5, 14 + (i % 2), 27)
    # Iron binding band & corner spikes across front parapet
    c.outline_rect(4, 23, 43, 26, kur[0])
    c.hline(5, 42, 24, stl[4])
    c.px(3, 24, ibu[6])
    c.px(44, 24, stl[4])
    # Tattered crimson orc clan pennant hanging under platform right (x=28..34, y=27..36)
    c.polygon([(28, 27), (34, 27), (33, 35), (31, 33), (29, 36)], red[2])
    c.hline(29, 33, 28, red[4])

    # Lit iron signal brazier torch mounted at top-right corner of watchtower (x=37..43, y=2..14)
    c.vline(39, 7, 14, kur[1])
    c.rect(37, 5, 41, 7, stl[3])
    c.rect(38, 3, 40, 5, org[4])
    c.px(39, 2, org[5])
    c.px(39, 4, R["white"][6])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-orc-wpn — 48x48 (3x3, Class A)
# 오크 대검·도끼 거치대
# ---------------------------------------------------------------------------
def make_orc_wpn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    red = R["red"]

    c.shadow_under(4, 45, 43, 46, dw[0])

    # Heavy 3/4 Slotted Timber Base Platform (x=4..43, y=37..44)
    c.outline_rect(4, 37, 43, 44, dw[0])
    c.rect(5, 38, 42, 41, cha[5])
    c.hline(5, 42, 38, cha[6])
    c.rect(5, 42, 42, 43, wod[2])

    # Left & Right A-Frame Timber Upright Posts (x=5..9 and x=38..42, y=10..42)
    for px0 in (5, 38):
        c.outline_rect(px0, 10, px0 + 4, 42, dw[0])
        c.vline(px0 + 1, 11, 41, cha[6])
        c.vline(px0 + 2, 11, 41, cha[4])
        c.vline(px0 + 3, 11, 41, wod[2])

    # Visible 3/4 Notched Horizontal Top Rail Beam (x=3..44, y=12..17)
    c.outline_rect(3, 12, 44, 17, dw[0])
    c.hline(4, 43, 13, cha[7])  # 3/4 sunlit top face of beam
    c.hline(4, 43, 14, cha[5])
    c.hline(4, 43, 15, cha[4])
    c.hline(4, 43, 16, wod[2])

    # --- 4 Massive Brutal High-Orc Weapons Mounted Upright ---
    # 1) Heavy Notched Butcher Cleaver (x=11..16, y=5..40)
    c.rect(12, 31, 14, 40, red[2])  # crimson-wrapped grip
    c.hline(11, 15, 30, stl[4])
    c.polygon([(12, 6), (16, 8), (16, 29), (12, 29)], kur[0])
    c.rect(13, 8, 15, 28, stl[4])
    c.vline(13, 7, 28, ibu[6])      # razor bevel edge
    c.rect(15, 16, 16, 18, None)    # brutal battle notch!

    # 2) Twin-Bladed Crimson Great-Axe (x=19..26, y=4..40)
    c.vline(22, 4, 40, cha[5])
    c.vline(23, 4, 40, wod[2])
    # Crescent axe blades left & right at y=7..19
    c.polygon([(18, 7), (22, 10), (22, 16), (18, 19), (17, 13)], ibu[6])
    c.vline(19, 9, 17, stl[4])
    c.polygon([(27, 7), (23, 10), (23, 16), (27, 19), (28, 13)], stl[4])
    c.vline(27, 9, 17, ibu[6])
    c.rect(21, 11, 24, 15, red[3])  # crimson leather axe-head binding

    # 3) Spiked Black-Iron Maul / Mace (x=29..34, y=6..40)
    c.vline(31, 16, 40, cha[5])
    c.vline(32, 16, 40, dw[2])
    c.rect(29, 7, 34, 15, kur[2])
    c.rect(30, 8, 32, 14, stl[4])
    for sy in (8, 11, 14):
        c.px(28, sy, ibu[6])
        c.px(35, sy, stl[4])
    c.px(31, 5, ibu[6])

    # 4) Jagged Saw-Backed Orc Greatsword leaning at right (x=35..38, y=6..40)
    c.rect(36, 31, 37, 40, cha[4])
    c.hline(34, 39, 30, ibu[5])
    c.vline(36, 6, 29, ibu[6])
    c.vline(37, 7, 29, stl[3])
    for sy in range(10, 27, 4):
        c.px(38, sy, stl[4])

    # Front retaining timber bar across rack waist (x=5..42, y=26..28)
    c.outline_rect(5, 26, 42, 28, dw[0])
    c.hline(6, 41, 27, cha[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-orc-drm — 48x32 (3x2, Class B)
# 거대 가죽 전쟁 북
# ---------------------------------------------------------------------------
def make_orc_drm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    mpl = R["maple"]
    stl = R["steel"]

    c.shadow_under(4, 45, 27, 30, dw[0])

    # Crossed heavy timber X-stand legs on Left (x=3..11) & Right (x=36..44)
    for lx0, lx1 in ((4, 11), (36, 43)):
        c.line(lx0, 9, lx1, 28, cha[5])
        c.line(lx0 + 1, 9, lx1 + 1, 28, dw[2])
        c.line(lx1, 9, lx0, 28, cha[6])
        c.line(lx1 + 1, 9, lx0 + 1, 28, dw[1])

    # Crimson-lacquered coopered war-drum barrel body (x=10..37, y=10..27)
    for y in range(11, 28):
        bulge = 1 if 15 <= y <= 22 else (0 if y < 25 else -1)
        lx = 11 - bulge
        rx = 36 + bulge
        for x in range(lx, rx + 1):
            rel = (x - lx) / max(1, rx - lx)
            if rel < 0.25:
                col = red[3]
            elif rel < 0.65:
                col = red[2]
            else:
                col = mpl[1]
            c.px(x, y, col)

    # Diagonal rawhide zig-zag tension cords & iron studs around drum belly (y=15..25)
    for x in range(12, 35, 4):
        c.line(x, 15, x + 2, 24, cha[6])
        c.line(x + 2, 24, x + 4, 15, cha[5])
        c.px(x, 15, stl[5])

    # Broad 3/4 Stretched Rawhide Drumhead Top Plane (cx=23.5, cy=10.5, rx=13.5, ry=5.5)
    c.ellipse(23.5, 10.5, 13.8, 5.6, dw[0])
    c.ellipse(23.5, 10.5, 12.6, 4.7, kin[3])
    c.ellipse(23.0, 10.2, 10.8, 3.9, crm[5])
    c.ellipse(22.0, 9.8, 7.5, 2.5, crm[6])

    # Painted Crimson Orc War-Claw Spiral Emblem in center of drumhead!
    c.ellipse(23.5, 10.5, 4.5, 1.8, red[3])
    c.ellipse(23.5, 10.5, 2.5, 0.9, crm[5])
    for fx in (20, 22, 25, 27):
        c.vline(fx, 8, 9, red[3])

    # Heavy Bone-Headed War Drumsticks resting across top-right rim
    c.line(26, 7, 37, 4, cha[6])
    c.rect(24, 6, 26, 8, crm[6])
    c.line(29, 10, 40, 7, cha[5])
    c.rect(27, 9, 29, 11, crm[6])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-orc-cag — 48x48 (3x3, Class A)
# 철창 포로 감옥 우리
# ---------------------------------------------------------------------------
def make_orc_cag() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dw = R["darkwood"]
    cha = R["cha"]
    til = R["tile"]

    c.shadow_under(5, 44, 43, 46, kur[0])

    # Heavy timber & iron cage floor pallet (x=5..42, y=37..44)
    c.outline_rect(5, 37, 42, 44, kur[0])
    c.rect(6, 38, 41, 41, cha[3])
    c.hline(6, 41, 38, cha[5])
    c.rect(6, 42, 41, 43, dw[2])

    # Back Cage Wall Bars (darker steel for crisp 3/4 interior depth, y=8..37)
    c.outline_rect(8, 8, 39, 37, kur[1])
    for bx in range(12, 38, 4):
        c.vline(bx, 9, 36, kur[2])

    # Hanging shackles, chains & tattered blue-grey prisoner cloak inside cage!
    c.vline(17, 13, 22, stl[3])
    c.outline_rect(16, 22, 18, 24, ibu[5])
    c.vline(30, 13, 20, stl[3])
    c.outline_rect(29, 20, 31, 22, ibu[5])
    # Tattered hunter cloak & straw heap on cage floor (x=18..32, y=31..37)
    c.polygon([(18, 37), (22, 31), (29, 32), (33, 37)], til[2])
    c.hline(22, 27, 32, til[4])

    # --- Visible 3/4 Iron-Grate Roof Plane (x=5..42, y=5..13, 9px deep!) ---
    c.polygon([(8, 5), (39, 5), (42, 13), (5, 13)], kur[0])
    c.polygon([(9, 6), (38, 6), (41, 12), (6, 12)], kur[2])
    # Crossed roof grate bars in 3/4 foreshortening
    for gx in range(10, 39, 5):
        c.line(gx, 6, gx - 1 if gx < 24 else gx + 1, 12, stl[4])
    c.hline(7, 40, 9, stl[4])
    c.hline(6, 41, 12, ibu[6])  # bright sunlit front roof frame bar
    # Brutal corner iron spikes on roof corners
    for sx, sy in ((8, 3), (39, 3), (5, 10), (42, 10)):
        c.vline(sx, sy, sy + 2, ibu[6])
        c.px(sx + 1, sy + 1, kur[0])

    # --- Front Iron-Bar Cage Wall & Padlocked Gate (x=5..42, y=13..38) ---
    c.outline_rect(5, 13, 42, 38, kur[0])
    # Thick corner angle-iron posts
    for px0 in (5, 40):
        c.vline(px0 + 1, 13, 38, ibu[5])
        c.vline(px0 + 2, 13, 38, kur[1])
    # Front vertical iron bars (every 4px)
    for fx in range(10, 39, 4):
        c.vline(fx, 14, 37, stl[5])
        c.vline(fx + 1, 14, 37, kur[0])
    # Mid-height riveted horizontal iron strap + heavy padlock on gate door (x=18..30)
    c.hline(6, 41, 25, stl[4])
    c.hline(6, 41, 26, kur[0])
    # Gate frame & heavy iron padlock at x=28..31, y=24..29
    c.vline(18, 15, 37, ibu[5])
    c.vline(30, 15, 37, ibu[5])
    c.rect(28, 25, 31, 29, kur[0])
    c.rect(29, 26, 30, 28, cha[6])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-orc-tot — 32x64 (2x4, Class A)
# 붉은 오크 부족 토템 폴
# ---------------------------------------------------------------------------
def make_orc_tot() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    crm = R["cream"]
    stl = R["steel"]
    ibu = R["ibushi"]
    stn = R["stone"]

    c.shadow_under(5, 27, 59, 62, dw[0])

    # Piled cairn stones & lashed base collar (x=6..25, y=50..60)
    c.ellipse(15.5, 56.5, 10.0, 4.0, stn[1])
    for sx, sy in ((8, 55), (14, 56), (20, 55), (11, 53), (17, 53)):
        c.rect(sx, sy, sx + 4, sy + 3, stn[3] if sx < 16 else stn[2])
        c.hline(sx, sx + 3, sy, stn[4])

    # Carved Heavy Timber Totem Pole Trunk (x=10..21, y=8..54)
    c.rect(10, 8, 21, 54, dw[0])
    for y in range(9, 54):
        c.px(11, y, cha[5])
        c.px(12, y, cha[6])
        c.px(13, y, cha[4])
        c.px(14, y, cha[4])
        c.px(15, y, cha[3])
        c.px(16, y, cha[3])
        c.px(17, y, wod[3])
        c.px(18, y, wod[2])
        c.px(19, y, wod[2])
        c.px(20, y, dw[1])

    # Wide Spiked Horizontal Totem Wings + Hanging Crimson War Streamers (x=2..29, y=15..39)
    c.outline_rect(3, 15, 28, 19, dw[0])
    c.hline(4, 27, 16, cha[6])
    c.hline(4, 27, 17, red[3])
    c.hline(4, 27, 18, wod[2])
    # Iron wingtip spikes
    c.px(2, 17, ibu[6])
    c.px(29, 17, stl[4])
    # Hanging tattered crimson cloth banners on left (x=4..8) and right (x=23..27)
    for bx0, bx1, col_m in ((4, 8, red[3]), (23, 27, red[2])):
        c.polygon([(bx0, 19), (bx1, 19), (bx1, 35), ((bx0 + bx1) // 2, 32), (bx0, 36)], col_m)
        c.vline(bx0 + 2, 22, 28, org[4])

    # Upper Fierce Carved Orc War-God Mask (y=18..31) with glowing eyes & ivory tusks!
    c.rect(11, 20, 20, 30, red[2])
    c.hline(11, 20, 20, cha[6])
    c.rect(12, 22, 14, 23, org[5])  # glowing war-paint left eye
    c.rect(17, 22, 19, 23, org[5])  # right eye
    c.rect(13, 27, 18, 29, dw[0])   # snarling mouth
    # Upward-curving white tusks
    c.vline(12, 26, 29, crm[6])
    c.vline(19, 26, 29, crm[5])
    c.px(15, 28, crm[5])
    c.px(16, 28, crm[5])

    # Lower Carved Clan Totem Face & Rope Bindings (y=34..48)
    c.hline(10, 21, 33, cha[6])
    c.hline(10, 21, 34, cha[4])
    c.rect(12, 37, 19, 45, wod[2])
    c.px(13, 39, org[4])
    c.px(18, 39, org[4])
    c.hline(13, 18, 43, crm[5])

    # Visible 3/4 Spiked Horned Crown Cap at Summit (x=8..23, y=2..10)
    c.ellipse(15.5, 8.5, 6.8, 2.5, cha[6])
    # Three iron crown spikes jutting upward
    for sx, yt in ((10, 4), (15, 2), (21, 4)):
        c.vline(sx, yt, 8, ibu[6])
        c.vline(sx + 1, yt + 1, 8, stl[3])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-orc-lut — 48x32 (3x2, Class C)
# 약탈품 현대 보급품 더미
# ---------------------------------------------------------------------------
def make_orc_lut() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cha = R["cha"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    mos = R["moss"]
    red = R["red"]
    org = R["orange"]

    c.shadow_under(4, 45, 27, 30, dw[0])

    # 1) Dented Modern Steel Hunter Guild Supply Crate on left-center (x=5..25, y=8..26)
    # 3/4 Visible steel crate lid top plane (y=8..14)
    c.outline_rect(5, 8, 25, 14, dw[0])
    c.rect(6, 9, 24, 13, stl[5])
    c.hline(6, 24, 9, ibu[6])
    # Front dented steel crate elevation (y=14..26)
    c.outline_rect(5, 14, 25, 26, dw[0])
    c.rect(6, 15, 24, 25, stl[3])
    # Glowing cyan Hunter Association stripe & orc claw slash dent across crate
    c.hline(7, 23, 18, gls[5])
    c.hline(7, 23, 19, til[4])
    c.line(11, 12, 18, 23, dw[0])
    c.line(12, 12, 19, 23, stl[1])

    # 2) Captured Olive Raid Duffel Pack & Wooden Ammo Box on right (x=24..43, y=10..26)
    c.outline_rect(25, 11, 42, 17, dw[0])
    c.rect(26, 12, 41, 16, cha[5])
    c.outline_rect(25, 17, 42, 26, dw[0])
    c.rect(26, 18, 41, 25, cha[3])
    # Spilled orange mana ration canisters on top of wooden box
    c.rect(29, 8, 32, 13, org[4])
    c.px(30, 9, org[5])
    c.rect(34, 9, 37, 13, gls[5])

    # 3) Olive Canvas Pack in front-left (x=3..14, y=18..28)
    c.ellipse(9.0, 23.5, 5.5, 4.2, mos[2])
    c.hline(6, 12, 21, mos[4])
    c.vline(9, 20, 26, cha[6])  # strap

    # 4) Cracked Modern Hunter Riot/Tower Shield leaning in front-center (x=17..29, y=14..28)
    c.polygon([(19, 14), (28, 15), (29, 23), (23, 28), (17, 23)], dw[0])
    c.polygon([(20, 15), (27, 16), (28, 22), (23, 27), (18, 22)], til[4])
    c.outline_rect(21, 17, 25, 20, gls[6])  # cracked visor viewport
    # Splashed red orc clan mark smeared over captured shield
    c.line(20, 17, 26, 24, red[3])
    c.line(26, 17, 20, 24, red[3])

    # Crude orc rope binding lashed over the whole loot pile
    c.line(6, 14, 41, 21, cha[6])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-orc-mud — 48x32 (3x2, Class D, decal=True)
# 짓밟힌 진흙·족적 바닥 (Walkable flat decal)
# ---------------------------------------------------------------------------
def draw_orc_bootprint(c: Canvas, cx: int, cy: int, dir_right: bool) -> None:
    """Stamp a flat heavy clawed orc boot/footprint impression into wet mud."""
    dw = R["darkwood"]
    sol = R["soil"]
    ear = R["earth"]

    # Heel & broad forefoot depression
    hx = cx - 2 if dir_right else cx + 2
    fx = cx + 2 if dir_right else cx - 2
    c.rect(hx - 1, cy - 1, hx + 1, cy + 1, dw[1])
    c.rect(fx - 1, cy - 2, fx + 2, cy + 2, dw[1])
    # Sunlit mud ridge pushed up on bottom-right edge of footprint
    c.hline(min(hx, fx) - 1, max(hx, fx) + 2, cy + 3, ear[2])
    c.hline(min(hx, fx), max(hx, fx) + 1, cy - 3, sol[1])
    # Three claw marks at toe end
    tx = fx + 3 if dir_right else fx - 2
    for dy in (-2, 0, 2):
        c.px(tx, cy + dy, dw[0])


def make_orc_mud() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    ear = R["earth"]
    dw = R["darkwood"]

    # Irregular flat trampled mud decal patch (no standing wall)
    lobes = [
        (24.0, 16.0, 18.0, 9.5),
        (10.5, 15.0, 7.5, 6.0),
        (37.5, 16.5, 7.5, 6.0),
        (17.0, 9.5, 8.0, 4.5),
        (31.0, 22.0, 8.5, 4.5),
    ]
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, sol[1])
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 1.5, ry - 1.2, sol[2])

    # Churn texture & puddles across mud patch
    for y in range(6, 26):
        for x in range(5, 43):
            if c.get_a(x, y) == 255:
                if (x * 5 + y * 7) % 13 == 0:
                    c.px(x, y, ear[1])
                elif (x * 3 + y * 11) % 17 == 0:
                    c.px(x, y, dw[2])

    # 5 Heavy Trampled High-Orc Boot/Claw Tracks crossing the mud
    draw_orc_bootprint(c, 11, 14, True)
    draw_orc_bootprint(c, 19, 20, True)
    draw_orc_bootprint(c, 26, 12, True)
    draw_orc_bootprint(c, 34, 18, True)
    draw_orc_bootprint(c, 22, 15, False)

    return c


# ---------------------------------------------------------------------------
# Batch registry, strict verifier & 5x2 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-orc-pal", 4, 3, "Class A", make_orc_pal),
    ("hg-w03-orc-tnt", 4, 3, "Class A", make_orc_tnt),
    ("hg-w03-orc-pot", 3, 2, "Class B", make_orc_pot),
    ("hg-w03-orc-twr", 3, 4, "Class A", make_orc_twr),
    ("hg-w03-orc-wpn", 3, 3, "Class A", make_orc_wpn),
    ("hg-w03-orc-drm", 3, 2, "Class B", make_orc_drm),
    ("hg-w03-orc-cag", 3, 3, "Class A", make_orc_cag),
    ("hg-w03-orc-tot", 2, 4, "Class A", make_orc_tot),
    ("hg-w03-orc-lut", 3, 2, "Class C", make_orc_lut),
    ("hg-w03-orc-mud", 3, 2, "Class D (Decal)", make_orc_mud),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha values {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b06 High-Orc Spiked Fortress (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
