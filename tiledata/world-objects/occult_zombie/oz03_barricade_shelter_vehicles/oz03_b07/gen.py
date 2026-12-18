#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b07.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b07
Title: 좀비 아포칼립스 훼손·감염 흔적·잔해 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban RPG top-down (distinct top plane + front face, moody overcast top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        """Scanline polygon fill without anti-aliasing."""
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.floor(xs[i] + 0.5)))
                xb = min(self.w - 1, int(math.ceil(xs[i + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, col)

    def auto_outline(self, outline_col: RGBA) -> None:
        """Add 4-connected 1px dark outline around current opaque silhouette inside canvas bounds."""
        orig = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x]:
                    continue
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < self.w and 0 <= ny < self.h and orig[ny, nx]:
                        self.px(x, y, outline_col)
                        break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w03-zmb-wall — 48x32px (3x2, Class A)
# 붉은 페인트 경고문·손자국 벽체 잔해 — Crumbled concrete slab scrawled with
# urgent red warning arrows and marks.
# ---------------------------------------------------------------------------
def make_zmb_wall() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    con = R["concrete"]
    pav = R["pavement"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Grounded base shadow & dust skirt
    c.ellipse(23.5, 27.5, 20.5, 3.2, ink[0])
    c.ellipse(23.5, 27.0, 18.0, 2.3, asp[0])

    # Jagged broken top silhouette profile per x in 6..41
    # Top edge y_top(x) and front-lip y_lip(x) giving 4-5px visible 3/4 top fracture plane
    top_y: dict[int, int] = {}
    for x in range(6, 42):
        if x < 10:
            ty = 11 - (x - 6)
        elif x < 16:
            ty = 6 + ((x - 10) // 3)
        elif x < 23:
            ty = 5 + (1 if x in (18, 19) else 0)
        elif x < 29:
            ty = 8 + (1 if x == 26 else 0)  # deep V-notch fracture in top middle-right
        elif x < 36:
            ty = 6 + ((x - 29) // 4)
        else:
            ty = 8 + (x - 35)
        top_y[x] = ty

    # Fill concrete slab body (top plane + vertical front face down to y=26)
    for x in range(6, 42):
        ty = top_y[x]
        lip = ty + 4
        by = 26 if 8 <= x <= 39 else 25
        # Outline top & bottom
        c.px(x, ty - 1, ink[0])
        c.px(x, by + 1, ink[0])

        # 3/4 Top fractured concrete plane (overcast top-left light)
        for y in range(ty, lip):
            if y == ty:
                col = con[5] if x < 30 else con[4]
            elif y == lip - 1:
                col = con[6] if (x + y) % 5 != 0 else con[4]
            else:
                col = con[4] if (x * 3 + y) % 4 != 0 else pav[3]
            c.px(x, y, col)

        # Front vertical concrete wall face
        for y in range(lip, by + 1):
            if y == lip:
                col = con[1]  # crisp step shadow under broken top lip
            elif y >= by - 1:
                col = mos[1] if (x % 5 in (1, 2)) else pav[1]
            else:
                # Subtle overcast vertical gradient + concrete mottled grain
                base_idx = 3 if (x < 28 and y < 21) else 2
                if (x * 7 + y * 5) % 11 == 0:
                    col = con[base_idx + 1]
                elif (x * 5 + y * 3) % 13 == 0:
                    col = pav[base_idx - 1]
                else:
                    col = con[base_idx]
            c.px(x, y, col)

    # Left & right jagged broken side edges + outlines
    for y in range(10, 26):
        lx = 5 if y % 4 != 0 else 6
        rx = 42 if y % 3 != 0 else 41
        c.px(lx, y, ink[0])
        if lx == 5:
            c.px(6, y, con[4])  # left edge catchlight
        c.px(rx, y, ink[0])
        if rx == 42:
            c.px(41, y, pav[1])  # right shaded broken face

    # Exposed chipped aggregate/brick pocket on upper-right fracture (x=24..29, y=11..15)
    c.rect(24, 12, 28, 14, brk[1])
    c.px(25, 12, brk[3])
    c.px(27, 13, brk[2])
    c.px(26, 14, pav[1])

    # Concrete form-tie holes & vertical hairline fracture crack
    for hx, hy in ((11, 15), (35, 16)):
        c.px(hx, hy, ink[0])
        c.px(hx + 1, hy, con[1])
    c.line(25, 12, 23, 18, ink[0])
    c.line(23, 18, 24, 24, pav[0])

    # Protruding twisted rusted rebar rods from broken top & side concrete!
    # Left angled rebar
    c.line(7, 12, 3, 9, cha[3])
    c.px(3, 8, stl[4])
    c.px(4, 10, ink[0])
    # Top notch bent rebar rods
    c.line(25, 8, 24, 3, cha[4])
    c.px(24, 2, stl[4])
    c.line(27, 8, 30, 4, stl[2])
    c.px(30, 4, cha[5])
    # Right side protruding horizontal rebar
    c.hline(42, 45, 15, cha[3])
    c.px(45, 14, cha[5])
    c.hline(42, 44, 20, stl[2])

    # --- Urgent Red Spray-Painted Warning Arrow ("-->") + Warning "X" / Marks ---
    # Bold scrawled red warning arrow pointing right across x=11..26, y=16..21
    c.hline(11, 23, 18, red[2])
    c.hline(12, 24, 19, red[3])
    c.px(11, 19, mpl[3])
    # Arrowhead
    c.line(21, 15, 25, 18, red[3])
    c.line(21, 16, 24, 18, red[2])
    c.line(21, 22, 25, 19, red[2])
    c.line(22, 21, 24, 19, mpl[3])
    # Spray paint drips hanging from shaft & arrowhead
    c.vline(14, 20, 23, red[1])
    c.vline(19, 20, 22, red[2])
    c.vline(24, 20, 24, red[1])

    # Desperate dragged bloody/red handprints on right half (x=30..38)
    # Upper right handprint (palm + 4 splayed fingers + smear drag)
    c.rect(31, 16, 33, 18, red[2])
    c.px(32, 17, red[3])
    c.px(30, 14, red[2])  # thumb/index
    c.px(31, 14, red[3])
    c.px(32, 13, red[2])
    c.px(34, 14, red[2])
    c.vline(31, 19, 23, red[1])  # dragged smear down wall
    c.vline(33, 19, 22, brk[1])

    # Lower secondary dark smear & warning exclamation mark near left
    c.vline(9, 15, 18, red[3])
    c.px(9, 20, red[3])

    # Torn yellow-black quarantine caution tape fluttering off left corner (x=5..10, y=20..25)
    for step, (tx, ty) in enumerate(((7, 21), (6, 22), (5, 23), (4, 24), (4, 25))):
        c.px(tx, ty, cha[7] if step % 2 == 0 else kur[1])
        c.px(tx + 1, ty, cha[5] if step % 2 == 0 else ink[0])

    # Fallen broken concrete chunks & red brick fragment along front base (y=25..29)
    for bx, by, bw in ((9, 26, 4), (17, 27, 5), (29, 26, 5), (37, 27, 3)):
        c.rect(bx, by, bx + bw, by + 2, ink[0])
        c.hline(bx + 1, bx + bw - 1, by, con[4])
        c.hline(bx + 1, bx + bw - 1, by + 1, pav[2])
    # One shattered red brick chip at x=24..26, y=27..28
    c.rect(24, 27, 27, 29, ink[0])
    c.hline(25, 26, 27, brk[4])
    c.hline(25, 26, 28, brk[2])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-zmb-rub — 48x32px (3x2, Class B)
# 무너진 콘크리트 벽돌·철근 붕괴 더미 — Jagged heap of shattered grey concrete
# blocks, exposed rebar, and dust.
# ---------------------------------------------------------------------------
def make_zmb_rub() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    con = R["concrete"]
    pav = R["pavement"]
    stn = R["stone"]
    kin = R["kinari"]
    brk = R["brick"]
    stl = R["steel"]
    cha = R["cha"]
    asp = R["asphalt"]
    ear = R["earth"]

    # Irregular grounded dust & rubble base skirt (y=18..29)
    c.ellipse(23.5, 23.5, 20.5, 6.0, asp[0])
    c.ellipse(23.5, 23.0, 18.5, 5.2, stn[1])
    c.ellipse(21.0, 24.0, 15.0, 4.0, ear[1])
    c.ellipse(27.0, 24.5, 13.0, 3.5, pav[2])

    # Helper for crisp 3/4 broken concrete block (top polygon + front cliff face)
    def draw_slab(x0: int, y0: int, w: int, top_h: int, front_h: int, tilt: int = 0) -> None:
        # Outline bounding shadow
        for x in range(x0, x0 + w):
            dy = (tilt * (x - x0)) // max(1, w - 1)
            ty = y0 + dy
            my = ty + top_h
            by = my + front_h
            c.px(x, ty - 1, ink[0])
            c.px(x, by, ink[0])
            for y in range(ty, my):
                if y == ty:
                    c.px(x, y, con[5])
                elif y == my - 1:
                    c.px(x, y, con[6] if x % 3 != 0 else con[4])
                else:
                    c.px(x, y, con[4] if (x + y) % 4 != 0 else stn[3])
            for y in range(my, by):
                if y == my:
                    c.px(x, y, con[1])
                elif y == by - 1:
                    c.px(x, y, pav[0])
                else:
                    c.px(x, y, con[2] if (x * 3 + y) % 5 != 0 else pav[1])
        # Vertical outlines
        dy_r = tilt
        c.vline(x0 - 1, y0, y0 + top_h + front_h - 1, ink[0])
        c.vline(x0 + w, y0 + dy_r, y0 + dy_r + top_h + front_h - 1, ink[0])

    # Back-left tilted structural slab
    draw_slab(8, 10, 12, 4, 5, tilt=-2)
    # Back-right broken concrete chunk
    draw_slab(28, 9, 11, 4, 5, tilt=2)

    # Protruding bent rusted rebar rods emerging from behind & out of main slab!
    c.line(13, 10, 7, 4, cha[3])
    c.px(7, 3, stl[4])
    c.line(15, 9, 13, 3, stl[3])
    c.px(13, 3, cha[5])
    c.line(33, 9, 40, 4, cha[4])
    c.px(40, 4, stl[4])
    c.line(35, 11, 43, 8, stl[2])

    # Central large fractured concrete bridge/wall slab (hero centerpiece, x=15..32, y=6..20)
    draw_slab(15, 6, 17, 6, 6, tilt=1)
    # Diagonal fracture split across centerpiece slab
    c.line(23, 6, 21, 12, ink[0])
    c.line(21, 12, 22, 18, ink[0])
    c.px(22, 8, con[6])
    c.px(20, 13, con[3])
    # Rebar poking right out of the front fracture face of main slab
    c.line(22, 15, 25, 20, cha[4])
    c.px(25, 20, stl[5])
    c.line(18, 15, 15, 19, stl[3])

    # Hollow broken cinderblock on lower right (x=29..41, y=15..25)
    draw_slab(30, 15, 11, 4, 5, tilt=1)
    # Two dark hollow cinderblock cavities on its front/side face
    c.rect(32, 20, 34, 22, ink[0])
    c.rect(37, 21, 39, 23, ink[0])
    c.px(32, 19, con[3])
    c.px(37, 20, con[3])

    # Tumbled shattered red-clay bricks & mortar chunks on lower left & front (adds rich color contrast)
    bricks = [
        (6, 18, 6, True),
        (11, 21, 6, False),
        (19, 21, 6, True),
        (25, 23, 5, False),
    ]
    for bx, by, bw, mortar in bricks:
        c.rect(bx - 1, by - 1, bx + bw, by + 3, ink[0])
        c.hline(bx, bx + bw - 1, by, brk[4])
        c.hline(bx, bx + bw - 1, by + 1, brk[3])
        c.hline(bx, bx + bw - 1, by + 2, brk[1])
        if mortar:
            c.hline(bx + 1, bx + 3, by, kin[4])
            c.px(bx + 2, by + 1, kin[3])

    # Settled grey concrete dust pockets & small scattered stone pebbles around perimeter
    for dx, dy, col in (
        (16, 20, kin[3]), (17, 20, kin[4]), (18, 20, kin[2]),
        (27, 21, kin[3]), (28, 21, kin[4]), (28, 22, ear[3]),
        (5, 23, stn[3]), (4, 24, pav[2]),
        (42, 22, stn[4]), (43, 23, pav[1]),
        (15, 26, con[4]), (16, 26, pav[2]),
        (33, 26, con[4]), (34, 26, pav[1]),
        (22, 27, brk[3]), (23, 27, ink[0]),
    ):
        c.px(dx, dy, col)

    c.auto_outline(ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-zmb-lug — 48x32px (3x2, Class A)
# 피난민 버리고 간 캐리어·가방 더미 — Cluster of tumbled hard-shell suitcases
# and spilled clothing abandoned mid-flight.
# ---------------------------------------------------------------------------
def make_zmb_lug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    mpl = R["maple"]
    crm = R["cream"]
    wht = R["white"]
    tel = R["teal"]
    pnk = R["pink"]
    mos = R["moss"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Grounded shadow cluster beneath suitcases & spilled clothes
    c.ellipse(24.0, 24.5, 20.0, 5.2, ink[0])
    c.ellipse(24.0, 24.0, 18.0, 4.2, asp[0])

    # --- 1) Back-Left Upright Hard-Shell Rolling Suitcase (Navy/Blue, x=6..19, y=4..24) ---
    # Extended chrome telescopic handle (x=10..15, y=3..9)
    c.hline(10, 15, 3, ink[0])
    c.hline(10, 15, 4, kur[2])  # black plastic handle grip
    c.px(11, 4, kur[4])
    c.vline(10, 5, 9, stl[4])
    c.vline(11, 5, 9, ink[0])
    c.vline(15, 5, 9, stl[3])
    c.vline(14, 5, 9, ink[0])

    # Suitcase 3/4 top lid plane (x=6..19, y=8..12)
    c.rect(6, 8, 19, 23, ink[0])
    c.rect(7, 9, 18, 11, blu[4])
    c.hline(8, 17, 9, blu[5])
    c.hline(7, 18, 11, blu[3])
    # Top carry strap & corner bumpers
    c.hline(11, 14, 10, kur[1])
    c.px(7, 9, kur[2])
    c.px(18, 9, kur[2])

    # Suitcase ribbed vertical front polycarbonate body (x=7..18, y=12..22)
    for y in range(12, 23):
        for x in range(7, 19):
            if y == 12:
                col = nav[2]
            elif x >= 16:
                col = nav[1]  # right side turn into shadow
            elif x in (9, 12, 15):
                col = blu[3] if y < 19 else blu[2]  # molded vertical shell ribs
            else:
                col = blu[2] if y < 20 else nav[2]
            c.px(x, y, col)
    # Dark zipper track & caster wheels at bottom
    c.vline(16, 11, 22, kur[0])
    c.rect(7, 23, 9, 24, kur[1])
    c.rect(16, 23, 18, 24, kur[1])
    # White paper evacuation luggage tag fluttering from top handle
    c.rect(16, 6, 18, 8, wht[5])
    c.px(17, 7, red[3])

    # --- 2) Center Fallen Half-Open Hard-Shell Suitcase (Burgundy/Red, x=15..36, y=10..26) ---
    # Back tilted half-open upper shell lid (x=17..33, y=9..15)
    c.rect(17, 9, 33, 15, ink[0])
    c.rect(18, 10, 32, 12, red[3])
    c.hline(19, 31, 10, red[4])
    c.rect(18, 13, 32, 14, crm[1])  # inner fabric lining of propped-open lid

    # Lower suitcase tray resting on ground (x=15..35, y=15..25)
    c.rect(15, 15, 35, 25, ink[0])
    # Top rim / open interior packed with messy clothes (y=15..19)
    c.rect(16, 15, 34, 19, crm[2])
    # Packed clothing colors inside open tray
    c.rect(17, 15, 22, 18, tel[3])
    c.hline(18, 21, 15, tel[4])
    c.rect(23, 14, 28, 18, crm[5])
    c.hline(24, 27, 14, crm[6])
    c.rect(29, 15, 33, 18, pnk[3])
    c.px(30, 15, pnk[4])
    # Elastic X-packing strap snapped across interior
    c.line(18, 15, 31, 18, kur[2])

    # Suitcase lower tray front vertical wall (x=16..34, y=20..24)
    for y in range(20, 25):
        for x in range(16, 35):
            if y == 20:
                col = kur[1]  # black zipper rim
            elif y == 21:
                col = red[3] if x < 30 else red[2]
            else:
                col = red[2] if (x % 4 != 0) else mpl[2]
            c.px(x, y, col)
    # Combination lock latch & sideways caster wheels sticking out right end (x=35..37)
    c.rect(24, 20, 26, 21, stl[5])
    c.rect(35, 17, 37, 18, kur[2])
    c.rect(35, 22, 37, 23, kur[1])

    # --- 3) Spilled Clothing Trailing Across Front Ground (x=11..28, y=22..29) ---
    # Cream knit sweater sleeve draped over front rim onto asphalt
    c.poly([(21, 18), (26, 18), (28, 26), (22, 28), (19, 24)], crm[4])
    c.line(22, 19, 25, 25, crm[5])
    c.line(20, 24, 23, 27, crm[2])
    # Teal cloth shirt spilled to the left front
    c.poly([(13, 24), (19, 22), (20, 26), (14, 28), (11, 26)], tel[2])
    c.hline(14, 18, 24, tel[4])
    c.hline(13, 17, 25, tel[3])
    # Dropped pink scarf / child's garment on lower right
    c.rect(27, 25, 32, 27, pnk[3])
    c.hline(28, 31, 25, pnk[4])

    # --- 4) Front-Right Olive Evacuee Backpack / Duffel (x=31..43, y=14..26) ---
    c.rect(32, 14, 42, 25, ink[0])
    # Rounded 3/4 backpack top dome (y=14..18)
    c.rect(33, 14, 41, 17, mos[3])
    c.hline(34, 40, 14, mos[4])
    # Front pouch & main pack body (y=18..24)
    c.rect(33, 18, 41, 24, mos[2])
    c.rect(34, 19, 40, 23, mos[1])
    c.hline(34, 40, 19, mos[3])
    # Tan leather/webbing straps & brass buckles
    c.vline(35, 15, 23, cha[5])
    c.vline(39, 15, 23, cha[4])
    c.px(35, 20, stl[5])
    c.px(39, 20, stl[5])
    # Rolled sleeping pad strapped across top of backpack
    c.rect(33, 12, 41, 14, cha[6])
    c.hline(33, 41, 12, cha[7])

    c.auto_outline(ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-zmb-bio — 48x32px (3x2, Class B)
# 격리 구역 검붉은 감염 포자 덩굴 군락 — Ominous creeping dark crimson-and-black
# organic infection tendrils over stone.
# ---------------------------------------------------------------------------
def make_zmb_bio() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    flg = R["flagstone"]
    asp = R["asphalt"]
    brk = R["brick"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    aka = R["aka"]

    # Base fractured stone/concrete ground patch overtaken by dark necrotic biofilm
    c.ellipse(24.0, 19.5, 19.5, 8.2, asp[0])
    c.ellipse(23.5, 19.0, 17.0, 7.0, flg[1])
    # Exposed stone tile corners peeking under the creeping infection
    c.rect(7, 17, 12, 21, flg[2])
    c.hline(8, 11, 17, flg[3])
    c.rect(35, 18, 41, 22, flg[2])
    c.hline(36, 40, 18, flg[3])
    c.vline(24, 21, 26, ink[0])  # stone joint crack

    # Dark coagulated biomass mat coating center stone
    c.ellipse(23.5, 19.0, 14.5, 5.8, ink[0])
    c.ellipse(23.5, 18.8, 13.0, 5.0, brk[0])
    c.ellipse(23.5, 18.5, 11.0, 4.2, red[0])

    # Creeping arterial tendrils & root veins radiating outward across stone & beyond!
    tendrils = [
        [(16, 18), (11, 16), (7, 14), (4, 12)],
        [(14, 20), (9, 22), (5, 24), (3, 25)],
        [(19, 22), (16, 26), (13, 28)],
        [(24, 22), (25, 26), (27, 29)],
        [(30, 21), (36, 24), (41, 26), (44, 26)],
        [(32, 18), (38, 16), (42, 14), (44, 12)],
        [(28, 13), (33, 9), (37, 6)],
        [(18, 13), (13, 9), (10, 6)],
    ]
    for pts in tendrils:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0 + 1, x1, y1 + 1, ink[0])
            c.line(x0, y0, x1, y1, red[1] if i == 0 else brk[1])
        # Glowing capillary node along main tendril
        mx, my = pts[1]
        c.px(mx, my, red[3])

    # Helper for 3D bulbous 3/4 organic spore pustule / pod
    def draw_pod(cx: float, cy: float, rx: float, ry: float, orifice: bool = True) -> None:
        c.ellipse(cx, cy + 0.8, rx + 1.0, ry + 0.8, ink[0])
        c.ellipse(cx, cy, rx, ry, red[0])
        c.ellipse(cx - 0.4, cy - 0.5, rx * 0.82, ry * 0.80, red[1])
        c.ellipse(cx - 0.8, cy - 1.0, rx * 0.62, ry * 0.58, red[2])
        c.ellipse(cx - 1.1, cy - 1.4, rx * 0.40, ry * 0.38, mpl[4])
        # Wet fleshy top-left specular highlight
        hx, hy = int(cx - rx * 0.35), int(cy - ry * 0.40)
        c.px(hx, hy, pnk[4])
        c.px(hx + 1, hy, red[4])
        # Dark pulsing spore crater/orifice at crown
        if orifice:
            ox, oy = int(cx + 0.5), int(cy - ry * 0.25)
            c.rect(ox - 1, oy, ox + 1, oy + 1, ink[0])
            c.px(ox, oy - 1, aka[5])
            c.px(ox - 1, oy + 1, red[3])

    # Back-row smaller budding spore sacs
    draw_pod(17.5, 11.5, 4.2, 3.8, orifice=False)
    draw_pod(29.5, 11.0, 4.5, 4.0, orifice=True)

    # Left & Right medium swollen crimson spore pods
    draw_pod(13.0, 16.5, 5.2, 4.5, orifice=True)
    draw_pod(33.5, 16.5, 5.4, 4.6, orifice=True)

    # Hero tall central pulsing spore heart sac (cx=23.5, cy=14.0)
    draw_pod(23.5, 14.0, 6.8, 6.4, orifice=True)
    # Extra veined ridges wrapping up the central spore sac
    c.line(20, 19, 22, 14, brk[0])
    c.line(26, 19, 25, 15, ink[0])
    c.px(23, 10, aka[6])  # eerie bioluminescent orange-red spore core glow!

    # Foreground small blister nodules
    draw_pod(19.0, 20.5, 3.2, 2.5, orifice=False)
    draw_pod(28.0, 20.5, 3.0, 2.4, orifice=False)

    # Tiny settled/wafting glowing spore motes over the cluster (kept anchored or cleanly outlined)
    for sx, sy, scol in ((15, 7, aka[6]), (23, 5, pnk[4]), (31, 6, aka[5]), (9, 18, red[4]), (38, 20, mpl[4])):
        c.rect(sx - 1, sy - 1, sx + 1, sy + 1, ink[0])
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-zmb-door — 48x48px (3x3, Class A)
# 나무 판자로 급히 못질한 봉쇄 출입문 — Battered building doorway hastily
# barricaded with crisscrossed nailed timber planks.
# ---------------------------------------------------------------------------
def make_zmb_door() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dwd = R["darkwood"]
    red = R["red"]
    brk = R["brick"]
    cha = R["cha"]
    wht = R["white"]
    gls = R["glass"]
    mos = R["moss"]

    # Grounded shadow under concrete doorstep & wall pillars
    c.ellipse(23.5, 44.0, 19.5, 2.8, ink[0])

    # --- 1) 3/4 Concrete Building Wall Section & Top Wall Thickness Plane (x=6..41, y=3..42) ---
    c.rect(6, 3, 41, 42, ink[0])
    # 3/4 Top horizontal wall cut plane (y=4..7) showing sturdy architectural depth
    c.rect(7, 4, 40, 6, con[4])
    c.hline(7, 39, 4, con[5])
    c.hline(8, 40, 6, con[6])
    c.hline(7, 40, 7, con[1])  # front overhang shadow line

    # Left & right exterior concrete/tile wall pillars around doorway (x=7..12 and x=35..40, y=8..41)
    for y in range(8, 42):
        for x in list(range(7, 13)) + list(range(35, 41)):
            if y % 6 == 0:
                col = pav[1]  # mortar horizontal tile seam
            elif x in (7, 35):
                col = con[4]  # left edge highlight
            elif x == 40:
                col = pav[1]
            else:
                col = con[3] if y < 32 else (mos[1] if (x + y) % 5 == 0 else con[2])
            c.px(x, y, col)

    # Protruding 3/4 Concrete Doorway Lintel Canopy above door (x=10..37, y=7..11)
    c.rect(10, 7, 37, 11, ink[0])
    c.hline(11, 36, 7, con[5])
    c.hline(11, 36, 8, con[6])
    c.hline(11, 36, 9, con[3])
    c.hline(11, 36, 10, pav[1])

    # Quarantine yellow/red warning notice pasted on right concrete pillar (x=36..39, y=16..21)
    c.rect(36, 16, 39, 21, cha[7])
    c.hline(36, 39, 16, red[3])
    c.hline(37, 38, 18, kur[1])
    c.px(37, 20, red[2])

    # --- 2) Recessed Heavy Metal Double Doorway (x=12..35, y=11..41) ---
    c.rect(12, 11, 35, 41, ink[0])
    # Steel door frame jambs
    c.vline(13, 11, 40, stl[2])
    c.vline(34, 11, 40, stl[1])
    c.hline(13, 34, 11, stl[1])

    # Left & Right battered dark steel/glass apartment/commercial doors (x=14..22 and x=25..33)
    for side_x0, side_x1 in ((14, 22), (25, 33)):
        for y in range(12, 41):
            for x in range(side_x0, side_x1 + 1):
                col = stl[2] if (x < side_x0 + 3 and y < 28) else kur[2]
                if y >= 35:
                    col = kur[1]
                c.px(x, y, col)
        # Upper shattered wire-glass window panel in each door leaf (y=14..24)
        wx0, wx1 = side_x0 + 2, side_x1 - 2
        c.rect(wx0, 14, wx1, 24, ink[0])
        c.rect(wx0 + 1, 15, wx1 - 1, 23, gls[0])
        # Jagged broken glass shards remaining in corners
        c.px(wx0 + 1, 15, gls[4])
        c.px(wx0 + 2, 15, gls[3])
        c.px(wx1 - 1, 23, gls[3])

    # Dark ajar gap forced open down the center (x=23..24) + eerie scratch/blood leak!
    c.rect(23, 12, 24, 40, ink[0])
    # Bent metal door handles & broken chain
    c.rect(21, 26, 22, 28, stl[4])
    c.rect(25, 26, 26, 28, stl[3])
    # Blood smear & claw scratches around center gap
    c.vline(22, 19, 23, red[1])
    c.px(21, 20, red[2])
    c.line(26, 31, 29, 34, brk[2])
    c.line(26, 33, 28, 35, red[1])

    # --- 3) 3/4 Concrete Doorstep / Threshold Slab at Bottom (x=9..38, y=41..45) ---
    c.rect(9, 41, 38, 45, ink[0])
    c.hline(10, 37, 41, con[5])
    c.hline(10, 37, 42, con[4])
    c.hline(10, 37, 43, pav[2])
    c.hline(10, 37, 44, pav[1])
    # Dark dried blood drip on doorstep center
    c.hline(22, 25, 42, brk[1])
    c.px(23, 43, red[1])

    # --- 4) Hastily Nailed Crisscrossed Timber Barricade Planks! ---
    def draw_plank(x0: int, x1: int, y_left: float, y_right: float, thick: int, ramp: list[RGBA]) -> None:
        # 1px drop shadow cast onto door behind plank
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            yc = int(round(y_left + t * (y_right - y_left)))
            c.px(x, yc + thick + 1, ink[0])
        # Plank outline + 3/4 top edge + grained wood front face
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            yc = int(round(y_left + t * (y_right - y_left)))
            # Jagged splintered ends
            if x == x0 and (yc % 2 == 0):
                continue
            if x == x1 and (yc % 2 == 1):
                continue
            c.px(x, yc - 1, dwd[0])
            c.px(x, yc + thick, dwd[0])
            c.px(x, yc, ramp[5])  # 3/4 top plank thickness highlight!
            for dy in range(1, thick):
                if (x + dy * 3) % 7 == 0:
                    wcol = ramp[2]  # wood grain dark streak
                elif dy == 1:
                    wcol = ramp[4]
                else:
                    wcol = ramp[3]
                c.px(x, yc + dy, wcol)
        # Vertical end outlines
        yl_i = int(round(y_left))
        yr_i = int(round(y_right))
        c.vline(x0 - 1, yl_i, yl_i + thick - 1, dwd[0])
        c.vline(x1 + 1, yr_i, yr_i + thick - 1, dwd[0])

        # Bright hammered nail heads at left & right jamb anchor points!
        for nx in (11, 12, 35, 36):
            if x0 + 1 <= nx <= x1 - 1:
                nt = (nx - x0) / max(1, x1 - x0)
                ny = int(round(y_left + nt * (y_right - y_left))) + (1 if nx % 2 == 0 else thick - 2)
                c.px(nx, ny, stl[6])
                c.px(nx + 1, ny + 1, dwd[1])

    # Plank 1: Upper horizontal slightly-tilted cedar board
    draw_plank(8, 39, 14.0, 15.5, 4, ced)
    # Plank 2: Long diagonal cross-brace plank (top-right to mid-left)
    draw_plank(9, 38, 25.0, 18.0, 4, flw)
    # Plank 3: Heavy mid-lower horizontal weathered wood plank
    draw_plank(7, 40, 28.5, 27.5, 5, wod)
    # Plank 4: Lower opposite-angle diagonal plank
    draw_plank(9, 38, 33.5, 38.0, 4, ced)

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-zmb-strt — 48x32px (3x2, Class A)
# 뒤집힌 구조용 들것·구급 가방 잔해 — Overturned emergency stretcher surrounded
# by spilled bandage rolls and IV bags.
# ---------------------------------------------------------------------------
def make_zmb_strt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Grounded contact shadows beneath overturned stretcher & trauma bag
    c.ellipse(20.0, 21.5, 16.5, 4.5, ink[0])
    c.ellipse(20.0, 21.0, 14.5, 3.5, asp[0])
    c.ellipse(37.0, 24.5, 6.8, 3.0, ink[0])

    # --- 1) Overturned / Side-Tilted Folding Ambulance Stretcher (x=4..35, y=6..23) ---
    # Tilted on its long edge in 3/4 view: orange emergency vinyl bed angled up-back (y=8..19)
    # while aluminum folding X-legs & small wheels stick out forward-upward!
    # Back/upper tubular aluminum side pole (x=4..34, y=7..9)
    c.line(4, 10, 33, 6, ink[0])
    c.line(4, 11, 33, 7, stl[5])
    c.line(4, 12, 33, 8, stl[2])
    # Black rubber handgrips at pole ends
    c.rect(3, 10, 6, 12, kur[1])
    c.px(4, 10, kur[3])
    c.rect(32, 6, 35, 8, kur[1])
    c.px(33, 6, kur[3])

    # Tilted orange ambulance canvas bed (x=7..31)
    for x in range(7, 32):
        t = (x - 7) / 24.0
        yt = int(round(11 - t * 3.5))
        yb = yt + 7
        for y in range(yt, yb + 1):
            if y == yt:
                col = aka[6]
            elif y <= yt + 2:
                col = aka[5] if (x % 6 != 0) else aka[4]  # canvas crease lines
            elif y <= yt + 5:
                col = aka[4] if (x % 6 != 0) else mpl[3]
            else:
                col = mpl[2]
            c.px(x, y, col)

    # Grim dark crimson contamination/blood stain across center of orange canvas
    c.ellipse(19.0, 13.5, 3.8, 2.2, red[1])
    c.ellipse(19.5, 13.8, 2.2, 1.3, brk[0])

    # Lower resting tubular aluminum pole along ground (x=5..34)
    c.line(5, 18, 34, 15, stl[4])
    c.line(5, 19, 34, 16, stl[2])
    c.line(5, 20, 34, 17, ink[0])
    c.rect(4, 18, 7, 20, kur[1])
    c.rect(33, 14, 36, 16, kur[1])

    # Overturned folding aluminum X-legs & small ambulance caster wheels sticking up-front!
    # Left X-leg assembly + wheel in air & wheel on ground
    c.line(10, 11, 14, 19, stl[4])
    c.line(14, 10, 9, 19, stl[5])
    c.rect(8, 19, 10, 21, kur[1])   # wheel resting on pavement
    c.px(9, 20, stl[4])
    c.rect(13, 8, 15, 10, kur[1])   # overturned wheel sticking out!
    c.px(14, 9, stl[5])

    # Right X-leg assembly + wheels
    c.line(25, 9, 29, 17, stl[4])
    c.line(29, 8, 24, 17, stl[5])
    c.rect(23, 17, 25, 19, kur[1])
    c.px(24, 18, stl[4])
    c.rect(28, 6, 30, 8, kur[1])
    c.px(29, 7, stl[5])

    # Loose black patient restraint straps hanging off canvas onto ground
    c.line(16, 12, 17, 22, kur[1])
    c.px(17, 22, stl[5])  # metal buckle
    c.line(22, 11, 21, 20, kur[1])
    c.px(21, 20, stl[5])

    # --- 2) Red Paramedic Trauma Kit / First-Aid Duffel Bag (x=31..43, y=17..26) ---
    c.rect(31, 17, 43, 26, ink[0])
    # 3/4 Top plane of medical bag (unzipped slightly)
    c.rect(32, 18, 42, 20, red[3])
    c.hline(33, 41, 18, red[4])
    c.hline(34, 39, 19, ink[0])     # unzipped dark opening
    c.hline(35, 37, 19, wht[5])     # gauze peeking inside bag!
    # Front face with crisp white medical cross & reflective silver stripe
    c.rect(32, 21, 42, 25, red[2])
    c.vline(33, 21, 25, stl[5])     # reflective paramedic stripe
    c.vline(41, 21, 25, stl[4])
    # Crisp 3x3 white cross emblem in center
    c.hline(36, 38, 23, wht[6])
    c.vline(37, 22, 24, wht[6])

    # --- 3) Spilled Unrolled Gauze Bandages & Clear IV Fluid Bag on Ground ---
    # Cylindrical white gauze roll (x=8..12, y=24..27) + snaking unrolled bandage ribbon
    c.rect(8, 24, 12, 27, ink[0])
    c.rect(9, 25, 11, 26, wht[5])
    c.px(9, 25, wht[6])
    # Unrolled white bandage strip snaking across x=12..25, y=25..28
    ribbon = [(12, 26), (13, 26), (14, 27), (15, 27), (16, 27), (17, 26), (18, 26), (19, 25), (20, 25), (21, 26), (22, 27), (23, 27)]
    for rx, ry in ribbon:
        c.px(rx, ry + 1, ink[0])
        c.px(rx, ry, wht[5] if rx % 3 != 0 else wht[3])
    c.px(16, 27, red[3])  # red blood spot on spilled gauze
    c.px(17, 26, red[2])

    # Clear plastic IV saline bag & thin tubing (x=22..29, y=21..25)
    c.rect(23, 21, 28, 25, ink[0])
    c.rect(24, 22, 27, 24, gls[4])
    c.hline(24, 26, 22, cwh[5])  # clear fluid highlight & white label
    c.px(25, 23, wht[5])
    # Thin IV tube curling left
    c.px(22, 23, gls[5])
    c.px(21, 24, gls[4])
    c.px(20, 23, gls[4])

    c.auto_outline(ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-zmb-crtr — 48x32px (3x2, Class C, decal)
# 폭발로 패인 아스팔트 도로 붕괴 구덩이 — Walkable cracked asphalt impact
# crater ringed with scorched rubble.
# ---------------------------------------------------------------------------
def make_zmb_crtr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    kur = R["kuro"]
    con = R["concrete"]
    sol = R["soil"]
    cha = R["cha"]
    pav = R["pavement"]

    # Irregular outer scorched & fractured asphalt apron (walkable Class C decal — organic, non-rectangular!)
    c.ellipse(24.0, 16.0, 18.5, 10.5, asp[2])
    c.ellipse(21.0, 15.0, 16.0, 9.5, tar[2])
    c.ellipse(27.0, 17.0, 15.5, 9.0, asp[1])

    # Radial blast fracture cracks extending out from crater into irregular asphalt lobes
    cracks = [
        [(13, 11), (8, 8), (4, 7)],
        [(11, 16), (6, 16), (3, 17)],
        [(14, 21), (9, 25), (6, 27)],
        [(23, 23), (22, 27), (24, 29)],
        [(33, 21), (39, 25), (43, 26)],
        [(36, 15), (42, 15), (45, 14)],
        [(33, 10), (38, 7), (42, 6)],
        [(24, 8), (25, 4), (23, 2)],
    ]
    for pts in cracks:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0 + 1, x1, y1 + 1, asp[2])
            c.line(x0, y0, x1, y1, ink[0])
            c.px(x0, y0 - 1, asp[4])  # subtle fractured lip highlight

    # Scorched blast soot ring surrounding crater lip
    c.ellipse(24.0, 16.0, 14.5, 8.2, asp[0])
    c.ellipse(24.0, 16.0, 13.0, 7.2, kur[1])

    # Upturned broken asphalt crust plates ringing the crater rim (top edges catch light)
    rim_plates = [
        (11, 12, 4, 2), (16, 8, 5, 2), (23, 7, 6, 2), (31, 9, 4, 2),
        (35, 13, 3, 3), (32, 20, 5, 2), (24, 22, 6, 2), (15, 21, 5, 2),
    ]
    for px0, py0, pw, ph in rim_plates:
        c.rect(px0, py0, px0 + pw, py0 + ph, asp[3])
        c.hline(px0, px0 + pw - 1, py0, asp[5])
        c.hline(px0, px0 + pw - 1, py0 + ph, ink[0])

    # --- Sunken 3/4 Crater Pit Interior (cx=24, cy=16, rx=11.5, ry=6.0) ---
    c.ellipse(24.0, 16.2, 11.5, 5.8, ink[0])

    # In 3/4 perspective, the NORTH (upper, y=10..15) inner cliff wall is visible!
    # Shows broken tarmac top crust -> grey concrete roadbed -> dark sub-soil
    for x in range(13, 36):
        dx = (x - 24.0) / 11.2
        if abs(dx) >= 1.0:
            continue
        y_top = int(round(16.0 - 5.6 * math.sqrt(1.0 - dx * dx)))
        c.px(x, y_top, ink[0])
        c.px(x, y_top + 1, asp[2])
        c.px(x, y_top + 2, con[2] if x % 3 != 0 else pav[1])
        c.px(x, y_top + 3, sol[2] if x % 2 == 0 else sol[1])
        c.px(x, y_top + 4, sol[0])

    # Deepest scorched center floor of the crater (y=15..20)
    c.ellipse(24.0, 17.5, 8.2, 3.3, kur[0])
    c.ellipse(24.0, 17.8, 5.8, 2.2, ink[0])
    # Exposed snapped utility pipe / rebar & faint scorch ash at pit bottom
    c.hline(19, 23, 16, stl_col := R["steel"][2])
    c.px(23, 16, cha[4])  # rusted snapped pipe mouth
    c.px(26, 17, cha[3])  # warm scorched earth speck
    c.px(22, 18, pav[2])  # ash fleck

    # South inner lip sharp overhang (y=20..22) occluding south pit wall in 3/4 view
    for x in range(15, 34):
        dx = (x - 24.0) / 10.5
        if abs(dx) < 1.0:
            y_bot = int(round(16.2 + 5.4 * math.sqrt(1.0 - dx * dx)))
            c.px(x, y_bot, asp[4])
            c.px(x, y_bot - 1, ink[0])

    # Scattered small scorched concrete & tarmac pebbles around outer perimeter
    for rx, ry, rcol in (
        (8, 12, con[3]), (9, 13, ink[0]),
        (39, 11, con[4]), (40, 12, asp[0]),
        (12, 24, asp[4]), (13, 24, ink[0]),
        (36, 23, con[3]), (37, 23, ink[0]),
        (29, 6, asp[4]), (18, 26, tar[4]),
    ):
        c.px(rx, ry, rcol)

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-zmb-sign — 32x48px (2x3, Class A)
# 녹슨 철망에 묶인 붉은 구조 요청 천 — Chain-link fence post flying a bright
# red emergency SOS cloth banner.
# ---------------------------------------------------------------------------
def make_zmb_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    con = R["concrete"]
    pav = R["pavement"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    wht = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Grounded shadows under left concrete footing & right fence anchor
    c.ellipse(9.0, 43.5, 6.2, 2.2, ink[0])
    c.ellipse(25.0, 43.0, 4.0, 1.8, ink[0])
    c.hline(12, 24, 43, asp[0])  # thin fence shadow line along ground

    # --- 1) Cracked 3/4 Concrete Fence Footing Block on Left (x=4..13, y=37..43) ---
    c.rect(4, 37, 13, 43, ink[0])
    c.rect(5, 38, 12, 39, con[4])
    c.hline(5, 11, 38, con[5])
    c.rect(5, 40, 12, 42, pav[2])
    c.vline(11, 40, 42, pav[1])
    c.px(8, 41, ink[0])  # crack in concrete base

    # Secondary smaller concrete anchor stub on right (x=23..27, y=39..43)
    c.rect(23, 39, 27, 43, ink[0])
    c.hline(24, 26, 40, con[4])
    c.rect(24, 41, 26, 42, pav[2])

    # --- 2) Rusted Steel Fence Posts & Bent Top Pipe Rail ---
    # Main tall left steel pipe post (x=7..10, y=4..38)
    c.rect(6, 4, 10, 38, ink[0])
    for y in range(5, 38):
        rust = (y in (11, 12, 22, 23, 33))
        c.px(7, y, cha[4] if rust else stl[4])
        c.px(8, y, cha[5] if rust else stl[5])  # cylindrical highlight
        c.px(9, y, cha[2] if rust else stl[2])
    # Rounded 3/4 post dome cap (y=3..5)
    c.hline(7, 9, 3, ink[0])
    c.hline(7, 9, 4, stl[5])
    c.px(8, 4, stl[6])

    # Right bent secondary fence support rod (x=24..26, y=8..40)
    for y in range(9, 40):
        rx = 25 if y > 13 else 24  # slightly bent inward at top!
        c.px(rx - 1, y, ink[0])
        c.px(rx, y, cha[3] if y % 5 == 0 else stl[3])
        c.px(rx + 1, y, ink[0])

    # Top horizontal rusted pipe rail (sagging 1px toward right, x=10..25, y=7..9)
    for x in range(10, 25):
        ry = 7 if x < 18 else 8
        c.px(x, ry - 1, ink[0])
        c.px(x, ry, cha[4] if x in (14, 15, 21) else stl[4])
        c.px(x, ry + 1, ink[0])

    # --- 3) Torn Diamond Chain-Link Wire Mesh (x=10..24, y=9..38) ---
    # Crisp 1px diagonal diamond wire lattice with transparent gaps + jagged zombie breach hole in lower-right!
    for y in range(9, 39):
        for x in range(10, 24):
            # Torn hole in lower right (x>=17, y>=29)
            if x >= 17 and y >= 29 and (x + y) > 47:
                continue
            on_wire = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            if on_wire:
                wcol = cha[3] if ((x * 3 + y) % 7 == 0) else (stl[3] if (x + y) % 8 == 0 else stl[2])
                c.px(x, y, wcol)
    # Snapped loose wire ends curling around the breach hole
    c.px(17, 31, stl[4])
    c.px(19, 30, cha[4])
    c.px(16, 35, stl[4])

    # --- 4) Bright Red Emergency SOS Cloth Banner Tied to Post & Mesh (x=6..29, y=13..29) ---
    # Tied knots wrapping around left main post at y=14..16 and y=25..27
    c.rect(6, 13, 10, 16, ink[0])
    c.rect(7, 14, 9, 15, red[3])
    c.px(6, 15, red[4])  # knot tail sticking out left

    c.rect(6, 24, 10, 27, ink[0])
    c.rect(7, 25, 9, 26, red[2])
    c.px(6, 26, red[3])

    # Billowing tattered red cloth banner body (x=9..28, y=13..28)
    for x in range(10, 28):
        wave = int(round(math.sin((x - 10) * 0.45) * 1.1))
        yt = 14 + max(0, (x - 18) // 5) + (1 if wave > 0 else 0)
        yb = 26 + (1 if wave >= 0 else 0)
        # Tattered forked V-notch cut out of flying right edge (x>=24)
        for y in range(yt, yb + 1):
            if x >= 25 and 19 <= y <= 22:
                continue
            if x == 27 and y not in (16, 17, 24, 25):
                continue
            # Cloth drape shading
            if y == yt:
                col = red[4]
            elif y == yb:
                col = red[1]
            elif (x + y) % 7 == 0:
                col = mpl[2]  # deep diagonal cloth crease
            elif wave > 0 and y < yt + 5:
                col = red[4]
            else:
                col = red[3] if y < 22 else red[2]
            c.px(x, y, col)

    # Outline around the red cloth banner so it pops cleanly over the wire mesh!
    for x in range(10, 28):
        for y in range(12, 30):
            col = tuple(int(v) for v in c.buf[y, x])
            if col in (red[1], red[2], red[3], red[4], mpl[2]):
                for nx, ny in ((x, y - 1), (x, y + 1), (x + 1, y)):
                    if 0 <= nx < c.w and 0 <= ny < c.h:
                        ncol = tuple(int(v) for v in c.buf[ny, nx])
                        if ncol[3] == 0 or ncol in (stl[2], stl[3], cha[3]):
                            c.px(nx, ny, ink[0])

    # Hand-painted bold white "SOS" letters across the red cloth banner (x=11..23, y=17..23)
    # 'S' (x=11..13, y=17..21)
    c.hline(11, 13, 17, wht[6])
    c.px(11, 18, wht[5])
    c.hline(11, 13, 19, wht[6])
    c.px(13, 20, wht[5])
    c.hline(11, 13, 21, crm[5])

    # 'O' (x=15..18, y=17..21)
    c.hline(16, 17, 17, wht[6])
    c.vline(15, 18, 20, wht[6])
    c.vline(18, 18, 20, crm[5])
    c.hline(16, 17, 21, crm[5])

    # 'S' (x=20..22, y=18..22 — shifted 1px down following cloth sag!)
    c.hline(20, 22, 18, wht[6])
    c.px(20, 19, wht[5])
    c.hline(20, 22, 20, wht[6])
    c.px(22, 21, crm[5])
    c.hline(20, 22, 22, crm[4])

    # Faint white paint drips beneath 'O' and 'S'
    c.px(16, 22, crm[3])
    c.px(21, 23, crm[3])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-zmb-burn — 48x32px (3x2, Class A)
# 불탄 타이어·목재 바리케이드 검은 잔해 — Smoldering charred street barricade
# still glowing with faint orange embers.
# ---------------------------------------------------------------------------
def make_zmb_burn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    dwd = R["darkwood"]
    kin = R["kinari"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    mpl = R["maple"]
    org = R["orange"]

    # Grounded black soot, charcoal ash & ember-lit base skirt
    c.ellipse(24.0, 23.0, 20.5, 5.8, ink[0])
    c.ellipse(24.0, 22.8, 18.5, 4.8, kur[0])
    c.ellipse(23.5, 23.2, 14.5, 3.6, asp[1])
    # Grey-white wood ash drifts along outer ground rim
    for ax, ay in ((9, 25), (10, 25), (14, 26), (15, 26), (31, 26), (32, 26), (37, 24), (38, 24)):
        c.px(ax, ay, kin[3])

    # --- 1) Glowing Bed of Smoldering Orange Embers at Core (x=15..33, y=18..24) ---
    c.ellipse(23.5, 20.8, 9.0, 3.2, mpl[1])
    c.ellipse(23.5, 20.8, 7.0, 2.4, mpl[3])
    for ex, ey, ecol in (
        (18, 21, aka[5]), (19, 21, aka[6]), (20, 20, cha[7]),
        (23, 21, aka[6]), (24, 21, aka[7]), (25, 20, aka[5]),
        (28, 21, aka[5]), (29, 20, org[4]), (22, 22, mpl[4]), (26, 22, aka[4]),
    ):
        c.px(ex, ey, ecol)

    # --- 2) Two Burned Rubber Tires with Exposed Frayed Steel Radial Belts ---
    # Tire A: Flat/tilted burned tire on left-center (cx=16.5, cy=18.5, rx=8.0, ry=4.8)
    c.ellipse(16.5, 18.8, 8.2, 5.0, ink[0])
    c.ellipse(16.5, 18.2, 7.8, 4.5, kur[1])
    c.ellipse_ring(16.5, 17.8, 7.4, 4.1, 3.5, 1.9, kur[2])
    # Top charred tread ridges & grey ash crust
    for tx in range(11, 23, 2):
        c.px(tx, 14, kur[3])
        c.px(tx + 1, 21, kur[0])
    c.hline(13, 17, 14, kin[2])  # white-grey ash on upper tire shoulder
    # Inner tire hollow glowing faintly with embers!
    c.ellipse(16.5, 18.0, 3.3, 1.7, ink[0])
    c.px(16, 18, mpl[4])
    c.px(17, 18, aka[5])
    # Exposed frayed steel radial belt wires where right tire wall burned away
    c.line(21, 16, 24, 14, stl[3])
    c.line(22, 18, 25, 17, stl[4])
    c.px(23, 19, cha[4])

    # Tire B: Half-collapsed leaning burned tire on right-center (cx=29.5, cy=16.5, rx=7.5, ry=4.8)
    c.ellipse(29.5, 17.0, 7.6, 5.0, ink[0])
    c.ellipse(29.5, 16.4, 7.2, 4.5, kur[1])
    c.ellipse_ring(29.5, 16.0, 6.8, 4.0, 3.1, 1.7, kur[2])
    c.ellipse(29.5, 16.2, 3.0, 1.6, ink[0])
    c.px(29, 16, aka[4])
    # Burned-through breach gap & tangled steel radial wire mesh on upper-right rim
    c.rect(32, 12, 35, 14, ink[0])
    c.line(31, 12, 36, 11, stl[3])
    c.line(33, 14, 38, 13, stl[4])
    c.px(35, 12, cha[4])

    # --- 3) Charred Crisscrossed Barricade Timber Beams & Broken Sawhorse Leg ---
    def draw_charred_beam(x0: int, y0: int, x1: int, y1: int, ember_under: bool = False) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + t * (x1 - x0)))
            y = int(round(y0 + t * (y1 - y0)))
            c.px(x, y - 1, ink[0])
            # Ash-dusted upper charcoal edge
            c.px(x, y, kin[3] if (i % 4 == 0) else kur[3])
            # Cracked charcoal alligator-texture middle
            c.px(x, y + 1, dwd[1] if (i % 3 != 0) else kur[0])
            # Underside catching warm orange ember bounce light!
            if ember_under and (14 <= x <= 32) and (i % 2 == 0):
                c.px(x, y + 2, aka[5] if (i % 4 == 0) else mpl[3])
            else:
                c.px(x, y + 2, dwd[0])
            c.px(x, y + 3, ink[0])

    # Long diagonal charred barricade plank crossing from lower-left up to upper-right
    draw_charred_beam(6, 22, 36, 9, ember_under=True)
    # Crossed broken sawhorse beam slanting from upper-left down to lower-right
    draw_charred_beam(10, 9, 40, 22, ember_under=True)
    # Short snapped burnt stake jutting up in back-center
    c.line(23, 14, 22, 6, kur[1])
    c.line(24, 14, 23, 7, dwd[2])
    c.px(22, 6, kin[3])  # ash tip
    c.px(23, 8, aka[5])  # tiny glowing ember crack near tip!

    # Brightest pinpoint glowing ember sparks nestled at beam intersection (x=22..26, y=15..18)
    c.px(23, 16, aka[6])
    c.px(25, 17, aka[7])
    c.px(21, 17, mpl[4])

    c.auto_outline(ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-zmb-trc — 48x32px (3x2, Class C, decal)
# 아스팔트 위 어두운 얼룩·탄피 흔적(바닥) — Walkable grim dark street splatter
# scattered with tiny spent brass shell casings.
# ---------------------------------------------------------------------------
def make_zmb_trc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    brk = R["brick"]
    red = R["red"]
    dwd = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    kur = R["kuro"]
    stl = R["steel"]

    # Subtle irregular stained asphalt dampness halo tying the walkable Class C decal together
    c.ellipse(21.5, 16.0, 14.5, 7.2, asp[1])
    c.ellipse(29.0, 18.5, 10.5, 5.2, tar[1])

    # Hairline tarmac crack seam underneath splatter
    c.line(8, 12, 22, 15, asp[0])
    c.line(22, 15, 38, 13, asp[0])

    # --- 1) Grim Dark Dried Coagulated Street Splatter & Drag Streaks ---
    # Main irregular splatter pool (cx=19.5, cy=15.5) — dark dried crimson-brown & near-black core
    c.ellipse(19.5, 15.5, 8.2, 4.2, dwd[1])
    c.ellipse(18.5, 15.2, 6.8, 3.4, brk[0])
    c.ellipse(21.0, 16.2, 5.5, 2.7, red[0])
    c.ellipse(19.5, 15.5, 4.0, 2.0, ink[0])  # thickest dark coagulated center
    c.px(17, 14, brk[2])  # dried crust rim highlight
    c.px(22, 15, red[1])

    # Secondary smaller splatter droplets & directional drag streaks trailing upper-left!
    c.ellipse(11.5, 11.5, 3.2, 1.8, brk[0])
    c.ellipse(11.5, 11.5, 1.8, 1.0, red[0])
    # Dragged streak smear lines (3 parallel finger/body drag trails)
    for dy_off, col in ((-1, brk[0]), (0, red[0]), (1, dwd[1])):
        c.line(13, 13 + dy_off, 7, 9 + dy_off, col)
    c.px(5, 8, brk[1])
    c.px(27, 13, brk[0])
    c.px(28, 13, red[0])
    c.rect(25, 19, 27, 20, brk[0])

    # --- 2) Dropped Empty Curved Rifle Magazine on Asphalt (x=31..36, y=19..23) ---
    c.poly([(31, 20), (36, 18), (37, 21), (32, 23)], ink[0])
    c.line(32, 20, 35, 19, stl[3])
    c.line(32, 21, 36, 20, kur[2])
    c.px(31, 21, cha[5])  # brass follower/feed lip glint

    # --- 3) Scattered Spent Brass Shell Casings (12 crisp 2-3px casings in realistic ejection cluster!) ---
    # Each casing: 1px ground shadow + bright brass body (cha[6]/yel[4]) + glinting neck (yel[5]) + dark hollow mouth
    casings: list[tuple[int, int, str]] = [
        (12, 19, "h"),
        (15, 21, "d"),
        (19, 22, "h"),
        (23, 20, "v"),
        (26, 16, "h"),
        (29, 15, "d"),
        (31, 12, "h"),
        (34, 14, "v"),
        (37, 16, "h"),
        (39, 20, "d"),
        (28, 23, "h"),
        (22, 11, "h"),
    ]
    for cx, cy, orient in casings:
        if orient == "h":
            c.hline(cx, cx + 2, cy + 1, asp[0])  # tiny contact shadow
            c.px(cx, cy, cha[6])
            c.px(cx + 1, cy, yel[5])             # bright brass glint
            c.px(cx + 2, cy, ink[0])             # dark spent casing mouth
        elif orient == "v":
            c.px(cx + 1, cy + 1, asp[0])
            c.px(cx, cy, cha[6])
            c.px(cx, cy + 1, yel[5])
            c.px(cx, cy + 2, ink[0])
        else:  # diagonal casing
            c.px(cx + 1, cy + 2, asp[0])
            c.px(cx, cy, yel[5])
            c.px(cx + 1, cy + 1, cha[6])
            c.px(cx + 2, cy + 1, ink[0])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-zmb-wall", 3, 2, "Class A", make_zmb_wall),
    ("oz-w03-zmb-rub", 3, 2, "Class B", make_zmb_rub),
    ("oz-w03-zmb-lug", 3, 2, "Class A", make_zmb_lug),
    ("oz-w03-zmb-bio", 3, 2, "Class B", make_zmb_bio),
    ("oz-w03-zmb-door", 3, 3, "Class A", make_zmb_door),
    ("oz-w03-zmb-strt", 3, 2, "Class A", make_zmb_strt),
    ("oz-w03-zmb-crtr", 3, 2, "Class C (decal)", make_zmb_crtr),
    ("oz-w03-zmb-sign", 2, 3, "Class A", make_zmb_sign),
    ("oz-w03-zmb-burn", 3, 2, "Class A", make_zmb_burn),
    ("oz-w03-zmb-trc", 3, 2, "Class C (decal)", make_zmb_trc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b07 Outbreak Debris & Traces (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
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
