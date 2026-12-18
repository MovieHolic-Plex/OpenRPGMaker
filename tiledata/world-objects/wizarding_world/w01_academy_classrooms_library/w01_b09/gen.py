#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W01 batch w01_b09.

Slug: w01_academy_classrooms_library / Batch: w01_b09
Title: 마법성 복도·아치창·횃불·석조기둥 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w01-cor-arch-win (2x3 = 32x48, Class A, hang=True)
# Tall pointed gothic stone window glowing with jewel-toned stained glass panes.
# ---------------------------------------------------------------------------
def make_cor_arch_win() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    grn = R["green"]
    tea = R["teal"]
    pnk = R["pink"]
    cre = R["cream"]

    # Pointed Gothic outer arch span per row y=2..38
    outer_spans: dict[int, tuple[int, int]] = {
        2: (15, 16),
        3: (14, 17),
        4: (12, 19),
        5: (11, 20),
        6: (9, 22),
        7: (8, 23),
        8: (7, 24),
        9: (6, 25),
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (3, 28),
    }
    for y in range(17, 39):
        outer_spans[y] = (3, 28)

    # Outer carved Gothic stone voussoir frame
    for y, (x0, x1) in outer_spans.items():
        c.hline(x0, x1, y, stn[0])
        if x1 - x0 >= 3:
            # Left voussoirs sunlit, right voussoirs shaded
            mid = (x0 + x1) // 2
            c.hline(x0 + 1, mid, y, stn[5] if y < 16 else stn[4])
            c.hline(mid + 1, x1 - 1, y, stn[3] if y < 16 else stn[2])
            c.px(x0 + 1, y, con[6] if y < 22 else stn[5])
            c.px(x1 - 1, y, stn[2])
            # Ashlar stone mortar joints along jambs
            if y in (9, 15, 21, 27, 33):
                c.hline(x0 + 1, min(x0 + 3, mid), y, stn[2])
                c.hline(max(x1 - 3, mid + 1), x1 - 1, y, stn[1])

    # Inner recessed Gothic glazed opening (y=7..38)
    inner_spans: dict[int, tuple[int, int]] = {
        7: (14, 17),
        8: (12, 19),
        9: (11, 20),
        10: (10, 21),
        11: (9, 22),
        12: (9, 22),
        13: (8, 23),
        14: (8, 23),
        15: (7, 24),
        16: (7, 24),
    }
    for y in range(17, 39):
        inner_spans[y] = (7, 24)

    # Fill stained-glass mosaic backdrop with jewel tones + 3/4 left stone reveal
    for y, (ix0, ix1) in inner_spans.items():
        # Inner dark frame outline
        c.px(ix0 - 1, y, stn[0])
        c.px(ix1 + 1, y, stn[1])
        # 3/4 recessed stone wall reveal on left inside jamb (2px deep)
        c.px(ix0, y, stn[2])
        if ix1 - ix0 >= 6 and y >= 11:
            c.px(ix0 + 1, y, stn[1])
            gx0 = ix0 + 2
        else:
            gx0 = ix0 + 1
        gx1 = ix1

        for gx in range(gx0, gx1 + 1):
            # Mosaic diamond pattern driven by coordinates
            band = (y - 7) // 6
            diag = ((gx - 9) + (y - 15)) % 6
            rdiag = ((gx - 9) - (y - 15)) % 6
            if diag == 0 or rdiag == 0:
                col = kur[1]  # fine diagonal lead came
            elif band == 0:
                col = blu[4] if (gx + y) % 3 != 0 else pnk[3]
            elif band == 1:
                col = tea[4] if gx < 16 else blu[4]
            elif band == 2:
                col = red[4] if (gx < 13 or gx > 20) else yel[4]
            elif band == 3:
                col = blu[3] if (gx + y) % 2 == 0 else grn[4]
            else:
                col = nav[3] if gx > 16 else tea[3]
            c.px(gx, y, col)

    # Horizontal lead came bars across lancets
    for ly in (20, 26, 32):
        c.hline(9, 24, ly, kur[0])

    # Glowing jewel medallions inside left (x=11..13) & right (x=19..22) lancets
    for mcx, mcy, core_c, rim_c in [
        (12, 23, yel[5], red[4]),
        (20, 23, yel[5], red[4]),
        (12, 29, gls[6], tea[4]),
        (20, 29, pnk[4], blu[4]),
        (12, 35, ora[4], red[3]),
        (20, 35, grn[4], tea[3]),
    ]:
        c.rect(mcx - 1, mcy - 1, mcx + 1, mcy + 1, rim_c)
        c.px(mcx, mcy, core_c)
        c.px(mcx - 1, mcy - 1, cre[6])

    # Gothic stone tracery: central mullion (x=15..16, y=16..38) + Y-arches
    c.vline(15, 16, 38, stn[3])
    c.vline(16, 16, 38, stn[1])
    for dx, ty in [(1, 16), (2, 15), (3, 15), (4, 16), (5, 17)]:
        c.px(15 - dx, ty, stn[3])
        c.px(16 + dx, ty, stn[2])
        c.px(15 - dx, ty + 1, kur[0])
        c.px(16 + dx, ty + 1, kur[0])

    # Glowing Rose Oculus window in upper gothic apex (cx=16, cy=11..12)
    c.ellipse(16.0, 11.5, 3.6, 3.2, stn[1])
    c.ellipse(16.0, 11.5, 2.7, 2.4, kur[0])
    c.px(16, 11, cre[6])
    c.px(16, 12, yel[5])
    c.px(15, 11, red[4])
    c.px(17, 11, blu[5])
    c.px(15, 12, tea[4])
    c.px(17, 12, pnk[4])
    c.px(16, 10, yel[4])
    c.px(16, 13, ora[4])

    # Diagonal top-left sunlight glass sheen across stained glass
    for sx, sy in [(10, 18), (11, 19), (12, 20), (18, 18), (19, 19), (10, 27), (11, 28)]:
        c.px(sx, sy, gls[6])

    # Projecting 3/4 Carved Stone Window Sill (x=2..29, y=39..45)
    c.rect(2, 39, 29, 43, stn[0])
    # Visible 3/4 flat top sill ledge catching sunlight + colored stained-glass spill!
    c.hline(3, 28, 39, stn[5])
    c.hline(3, 28, 40, con[6])
    for sx, scol in [(11, red[5]), (12, yel[5]), (13, tea[5]), (19, pnk[4]), (20, gls[5]), (21, yel[5])]:
        c.px(sx, 39, scol)
        c.px(sx, 40, scol if sx in (12, 20) else con[6])
    # Front sill fascia + ashlar joints
    c.hline(3, 28, 41, stn[4])
    c.hline(3, 28, 42, stn[2])
    for jx in (9, 16, 22):
        c.vline(jx, 41, 42, stn[1])
    # Twin carved stone corbel brackets under sill + wall shadow
    for bx in (5, 23):
        c.rect(bx, 43, bx + 3, 45, stn[0])
        c.rect(bx + 1, 43, bx + 2, 44, stn[3])
        c.px(bx + 1, 43, stn[5])
    c.shadow_under(4, 28, 44, 45, pav[1])
    c.shadow_under(6, 27, 46, 46, pav[2])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-cor-torch-br (1x2 = 16x32, Class A, hang=True)
# Wrought-iron wall sconce holding a flickering golden flame torch.
# ---------------------------------------------------------------------------
def make_cor_torch_br() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    kur = R["kuro"]
    stl = R["steel"]
    dkw = R["darkwood"]
    wod = R["wood"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    cre = R["cream"]
    pav = R["pavement"]

    # Subtle downward wall contact shadow behind sconce bracket
    c.rect(7, 25, 11, 29, pav[1])
    c.px(8, 30, pav[1])

    # Gothic wrought-iron wall escutcheon backplate (x=5..10, y=14..29)
    c.vline(7, 13, 29, kur[0])
    c.vline(8, 13, 29, kur[0])
    c.rect(5, 15, 10, 27, kur[0])
    c.rect(6, 16, 9, 26, stl[2])
    c.vline(6, 16, 26, stl[4])  # top-left iron edge highlight
    c.vline(9, 16, 26, kur[2])
    # Warm firelight reflection on upper iron backplate + brass rivets
    c.hline(6, 9, 15, ora[2])
    c.px(6, 17, yel[4])
    c.px(9, 25, yel[3])

    # Diagonal wrought-iron support strut & lower retaining ring
    c.px(9, 24, kur[1])
    c.px(10, 22, stl[2])
    c.px(10, 20, stl[3])
    c.rect(6, 22, 9, 23, kur[0])
    c.hline(6, 8, 22, stl[4])

    # Pitch-wood torch shaft (x=7..8, y=14..26)
    c.vline(7, 14, 21, wod[4])
    c.vline(8, 14, 21, dkw[2])
    c.vline(7, 24, 26, wod[3])
    c.vline(8, 24, 26, dkw[1])
    c.hline(7, 8, 27, stl[3])  # iron bottom pommel

    # 3/4 Wrought-iron cresset ring & flared fire-basket prongs (x=4..11, y=11..17)
    c.rect(4, 16, 11, 17, kur[0])
    c.hline(5, 10, 16, stl[4])  # 3/4 front ring rim
    c.hline(5, 10, 17, kur[2])
    # Basket bowl & glowing pitch coals (y=11..15)
    c.rect(5, 12, 10, 15, kur[0])
    for px_x in (4, 6, 9, 11):
        c.vline(px_x, 11, 14, kur[1])
        c.px(px_x, 11, ora[3])  # fire-lit iron prong tips
    # Red-hot embers visible between iron bars
    c.px(5, 13, red[3])
    c.px(7, 13, ora[4])
    c.px(8, 13, red[4])
    c.px(10, 13, red[2])
    c.hline(6, 9, 12, ora[4])

    # Sculpted Asymmetric Flickering Golden Flame (y=1..11)
    # Outer dark-amber/crimson flame contour (material-colored soft dark ramp)
    flame_outer = [
        (7, 2), (6, 3), (7, 3), (5, 4), (8, 4), (10, 4),
        (4, 5), (9, 5), (10, 5), (4, 6), (11, 6),
        (4, 7), (11, 7), (3, 8), (11, 8),
        (4, 9), (11, 9), (4, 10), (11, 10), (5, 11), (10, 11),
    ]
    for fx, fy in flame_outer:
        c.px(fx, fy, red[2] if fy >= 7 else ora[2])

    # Mid orange-amber dancing flame body
    flame_mid = [
        (6, 4), (7, 4), (5, 5), (6, 5), (7, 5), (8, 5),
        (5, 6), (8, 6), (9, 6), (10, 6),
        (5, 7), (9, 7), (10, 7),
        (4, 8), (5, 8), (9, 8), (10, 8),
        (5, 9), (9, 9), (10, 9),
        (5, 10), (9, 10), (10, 10),
        (6, 11), (9, 11),
    ]
    for fx, fy in flame_mid:
        c.px(fx, fy, ora[4] if fx <= 7 else ora[3])

    # Bright golden inner flame
    for fx, fy in [
        (6, 5), (6, 6), (7, 6), (9, 6),
        (6, 7), (7, 7), (8, 7),
        (6, 8), (8, 8), (9, 8),
        (6, 9), (8, 9), (6, 10), (8, 10), (7, 11), (8, 11),
    ]:
        c.px(fx, fy, yel[4])

    # Incandescent white-gold flame core
    for fx, fy in [(7, 7), (7, 8), (7, 9), (8, 9), (7, 10), (8, 10)]:
        c.px(fx, fy, cre[6] if fy in (9, 10) and fx == 7 else yel[5])

    # Rising magic sparks
    c.px(5, 1, ora[4])
    c.px(10, 2, yel[4])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-cor-pillar (2x3 = 32x48, Class A)
# Fluted grey gothic stone corridor column with carved acanthus capital and plinth.
# ---------------------------------------------------------------------------
def make_cor_pillar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    mos = R["moss"]

    # Soft bottom-right ground contact shadow
    c.rect(6, 43, 29, 45, pav[0])
    c.hline(8, 28, 46, pav[1])
    c.rect(26, 41, 29, 44, asp[0])

    # --- 3/4 Top Plane: Carved Octagonal Gothic Abacus Slab (x=4..27, y=2..12) ---
    c.rect(4, 3, 27, 11, stn[0])
    c.hline(5, 26, 2, stn[0])
    # Chamfered top corners
    c.px(4, 3, None)
    c.px(27, 3, None)
    c.px(5, 3, stn[0])
    c.px(26, 3, stn[0])
    # Flat sunlit 3/4 stone top surface (y=3..9, 8px deep visible top plane)
    c.rect(5, 3, 26, 9, con[5])
    c.hline(6, 25, 3, con[6])  # top-left bright rim
    c.vline(5, 4, 9, con[6])
    # Recessed mason border groove & cross joint on top plane
    c.frame(7, 5, 24, 8, stn[3])
    c.hline(8, 23, 8, con[6])
    c.vline(15, 4, 9, stn[4])
    c.px(19, 6, stn[4])
    # Crisp front abacus lip & sculpted overhang fascia (y=10..12)
    c.hline(5, 26, 10, con[6])
    c.hline(5, 16, 11, stn[4])
    c.hline(17, 26, 11, stn[2])
    c.hline(5, 26, 12, stn[0])

    # --- Carved Acanthus Foliage Capital (x=5..26, y=13..20) ---
    c.rect(5, 13, 26, 16, stn[0])
    c.rect(6, 17, 25, 20, stn[0])
    # Under-cornice shadow
    c.hline(6, 25, 13, stn[1])
    # Left curled volute leaf (x=6..10)
    c.rect(6, 14, 10, 16, con[5])
    c.px(6, 14, con[6])
    c.px(8, 15, stn[2])  # spiral volute eye
    c.rect(7, 17, 10, 18, stn[4])
    # Central carved acanthus fronds (x=11..20)
    c.rect(11, 14, 20, 18, stn[3])
    for lx in (12, 15, 18):
        c.vline(lx, 14, 17, con[5] if lx <= 15 else stn[4])
        c.px(lx, 14, con[6] if lx == 12 else con[5])
        c.vline(lx + 1, 15, 18, stn[1])
    # Right shaded volute leaf (x=21..25)
    c.rect(21, 14, 25, 16, stn[2])
    c.px(23, 15, stn[0])
    c.px(22, 14, stn[4])
    c.rect(21, 17, 24, 18, stn[1])
    # Moulded astragal necking ring (y=19..20)
    c.hline(7, 17, 19, con[5])
    c.hline(18, 24, 19, stn[3])
    c.hline(7, 24, 20, stn[1])

    # --- Fluted Gothic Stone Shaft (x=7..24, y=21..36) ---
    c.rect(7, 21, 24, 36, stn[0])
    # 5 vertical flutes across x=8..23 with cylindrical top-left lighting
    flute_cols = [
        (8, con[4]),
        (9, stn[5]),
        (10, con[6]),  # sunlit arris ridge 1
        (11, stn[3]),  # flute hollow
        (12, con[5]),
        (13, con[6]),  # peak sunlit arris ridge 2
        (14, stn[2]),  # center flute hollow
        (15, stn[3]),
        (16, stn[4]),
        (17, con[4]),  # midtone arris ridge 3
        (18, stn[1]),  # shaded flute hollow
        (19, stn[2]),
        (20, stn[2]),
        (21, stn[3]),  # reflected arris ridge 4
        (22, stn[1]),
        (23, con[1]),
    ]
    for fx, fcol in flute_cols:
        c.vline(fx, 21, 36, fcol)
    # Arched flute caps at top (y=21) and bottom (y=36)
    for hx in (11, 14, 15, 18, 19, 22):
        c.px(hx, 21, stn[4] if hx < 17 else stn[2])
        c.px(hx, 36, con[5] if hx < 17 else stn[3])
    # Horizontal stone drum masonry joints (y=26, y=31)
    for jy in (26, 31):
        c.hline(8, 17, jy, stn[2])
        c.hline(18, 23, jy, stn[0])
        c.hline(8, 15, jy + 1, con[5])

    # --- Moulded Attic Base & 3/4 Square Stone Plinth (x=4..27, y=37..44) ---
    # Torus ring moldings (y=37..38)
    c.rect(6, 37, 25, 38, stn[0])
    c.hline(7, 17, 37, con[6])
    c.hline(18, 24, 37, stn[3])
    c.hline(7, 16, 38, stn[4])
    c.hline(17, 24, 38, stn[1])
    # Wide 3/4 square plinth block (x=4..27, y=39..44)
    c.rect(4, 39, 27, 44, stn[0])
    # Sunlit 3/4 top shoulder ledges of square plinth
    c.hline(5, 26, 39, con[5])
    c.hline(5, 18, 40, con[6])
    c.hline(19, 26, 40, stn[4])
    # Ashlar front plinth elevation (y=41..43)
    c.rect(5, 41, 15, 43, stn[4])
    c.rect(16, 41, 26, 43, stn[2])
    c.vline(5, 41, 43, con[5])
    c.vline(16, 41, 43, stn[1])  # center masonry block seam
    c.vline(17, 41, 43, stn[3])
    # Subtle corridor age moss touch at lower-left footing
    c.px(6, 43, mos[2])
    c.px(7, 43, mos[3])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-cor-trophy-cs (3x3 = 48x48, Class A)
# Oak and glass display cabinet gleaming with Quidditch cups, shields, and medals.
# ---------------------------------------------------------------------------
def make_cor_trophy_cs() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    blu = R["blue"]
    grn = R["green"]
    nav = R["navy"]
    mapl = R["maple"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground drop shadow (bottom-right)
    c.rect(4, 43, 46, 45, asp[0])
    c.hline(6, 45, 46, pav[1])

    # --- 3/4 Top Plane & Gothic Crest Pediment (x=2..44, y=2..14) ---
    c.rect(2, 5, 44, 14, dkw[0])
    # Flat sunlit 3/4 carved oak top deck (y=6..11 -> clear 3/4 top surface)
    c.rect(3, 6, 43, 11, wod[5])
    c.hline(3, 43, 6, ced[5])
    c.vline(3, 6, 11, ced[5])
    c.vline(43, 6, 11, wod[3])
    # Oak plank grain lines on top surface
    for gy in (8, 10):
        c.hline(4, 42, gy, wod[4])
    c.frame(5, 7, 41, 10, wod[3])
    c.hline(6, 40, 10, ced[5])

    # Carved Gothic crest pediment along rear-center crown + brass corner finials
    c.rect(14, 3, 32, 6, dkw[0])
    c.hline(17, 29, 2, dkw[0])
    c.rect(15, 4, 31, 6, wod[4])
    c.hline(18, 28, 3, ced[5])
    # Golden house emblem set in pediment center
    c.rect(22, 3, 24, 6, yel[4])
    c.px(23, 4, red[3])
    c.px(22, 3, cre[6])
    # Twin brass acorn finials at top-left & top-right corners
    for fx in (4, 42):
        c.px(fx, 3, yel[5])
        c.px(fx, 4, yel[3])

    # Overhanging front cornice & gothic dentil frieze (y=12..14)
    c.hline(3, 43, 12, ced[6])
    for dx in range(3, 44):
        c.px(dx, 13, wod[4] if dx % 2 == 0 else dkw[2])
    c.hline(3, 43, 14, dkw[0])

    # --- 3-Bay Mullioned Glass Display Body (x=3..43, y=15..35) ---
    c.rect(3, 15, 43, 35, dkw[0])
    # Outer vertical oak stiles & 2 gothic mullion bars (x=16..17, x=29..30)
    c.rect(4, 15, 5, 35, wod[5])
    c.vline(4, 15, 35, ced[5])
    c.rect(41, 15, 42, 35, wod[2])
    for mx in (16, 29):
        c.vline(mx, 15, 35, wod[4])
        c.vline(mx + 1, 15, 35, dkw[2])
        c.px(mx, 25, yel[4])  # brass latch knob

    bays = [(6, 15), (18, 28), (31, 40)]
    for bx0, bx1 in bays:
        # Deep velvet interior backdrop (royal navy upper, warm burgundy lower)
        c.rect(bx0, 16, bx1, 23, nav[0])
        c.vline(bx0, 16, 23, nav[1])
        c.rect(bx0, 26, bx1, 32, mapl[0])
        c.vline(bx0, 26, 32, mapl[1])
        # Gothic pointed top arch spandrels in oak inside each bay
        c.px(bx0, 16, wod[3])
        c.px(bx0 + 1, 16, wod[2])
        c.px(bx1, 16, dkw[2])
        c.px(bx1 - 1, 16, dkw[2])
        # Middle 3/4 oak display shelf (y=24..25) & lower deck (y=33..34)
        c.hline(bx0, bx1, 24, wod[4])
        c.hline(bx0, bx1, 25, yel[2])  # brass shelf edge trim
        c.hline(bx0, bx1, 33, wod[4])
        c.hline(bx0, bx1, 34, wod[3])

    # --- Bay 1 Trophies (x=6..15): Golden Quidditch Cup + Silver Goblet & Medal ---
    # Upper: Two-handled Golden Quidditch Cup (x=8..13, y=17..23)
    c.hline(9, 12, 17, yel[5])
    c.rect(9, 18, 12, 20, yel[4])
    c.px(9, 18, cre[6])
    c.px(10, 19, red[4])  # ruby centerpiece
    c.vline(8, 18, 19, yel[3])   # left handle
    c.vline(13, 18, 19, yel[2])  # right handle
    c.vline(10, 21, 22, yel[3])
    c.vline(11, 21, 22, yel[2])
    c.hline(9, 12, 23, dkw[3])
    # Lower: Silver chalice (x=7..10) + Gold medal on crimson ribbon (x=12..14)
    c.rect(8, 27, 10, 29, cwh[4])
    c.px(8, 27, cre[6])
    c.px(9, 30, cwh[3])
    c.hline(8, 10, 31, cwh[5])
    c.px(12, 27, red[4])
    c.px(14, 27, red[3])
    c.px(13, 28, red[4])
    c.rect(12, 29, 14, 31, yel[4])
    c.px(13, 30, cre[6])

    # --- Bay 2 Trophies (x=18..28): Grand Winged House Cup + Quartered Crest Shield ---
    # Upper: Grand Winged Championship Cup (x=19..27, y=16..23)
    c.hline(21, 25, 17, yel[5])
    c.rect(21, 18, 25, 20, yel[4])
    c.px(22, 18, cre[6])
    c.px(23, 19, grn[4])  # emerald jewel
    # Swept golden wings
    c.vline(19, 16, 18, yel[5])
    c.px(20, 18, yel[4])
    c.vline(27, 16, 18, ora[4])
    c.px(26, 18, yel[3])
    c.px(23, 21, yel[4])
    c.rect(21, 22, 25, 23, dkw[2])
    c.px(23, 22, yel[4])  # miniature plaque on cup plinth
    # Lower: Ornate Heraldic Achievement Shield (x=20..26, y=26..32)
    c.rect(20, 26, 26, 31, yel[4])
    c.hline(21, 25, 32, yel[3])
    c.px(20, 26, cre[6])
    # Quartered red & blue arms inside gold shield
    c.rect(21, 27, 22, 28, red[4])
    c.rect(24, 27, 25, 28, blu[4])
    c.rect(21, 30, 22, 31, blu[3])
    c.rect(24, 30, 25, 31, red[3])
    c.hline(21, 25, 29, yel[5])
    c.vline(23, 27, 31, yel[5])

    # --- Bay 3 Trophies (x=31..40): Arcane Crystal Star + Crossed-Wand Plaque & Medals ---
    # Upper: Crystal star trophy (x=32..35) + Brass wand shield (x=37..39)
    c.px(33, 17, cre[6])
    c.rect(32, 18, 34, 20, gls[5])
    c.px(33, 19, cre[6])
    c.hline(32, 34, 22, cwh[4])
    c.px(33, 21, gls[4])
    c.rect(36, 18, 39, 22, wod[3])
    c.px(37, 19, yel[5])
    c.px(38, 20, yel[4])
    c.px(38, 19, yel[4])
    c.px(37, 20, yel[5])
    # Lower: Twin ribbons & medals (sapphire & emerald)
    c.vline(33, 27, 28, blu[4])
    c.rect(32, 29, 34, 31, yel[5])
    c.px(32, 29, cre[6])
    c.vline(38, 27, 28, grn[4])
    c.rect(37, 29, 39, 31, cwh[5])

    # Subtle diagonal glass specular reflection streaks across panes
    for gx, gy in [
        (6, 18), (7, 17), (6, 20), (7, 19), (8, 18),
        (18, 18), (19, 17), (18, 28), (19, 27),
        (31, 18), (32, 17), (39, 31), (40, 30),
    ]:
        c.px(gx, gy, gls[6])

    # --- Lower Carved Gothic Oak Drawer Base & Bracket Feet (x=2..44, y=35..44) ---
    c.rect(2, 35, 44, 42, dkw[0])
    c.hline(3, 43, 35, ced[5])  # waist ledge highlight
    c.rect(3, 36, 43, 41, wod[3])
    c.vline(3, 36, 41, ced[4])
    for px0, px1 in [(5, 15), (18, 28), (31, 41)]:
        c.frame(px0, 37, px1, 40, dkw[2])
        c.rect(px0 + 1, 38, px1 - 1, 39, wod[4])
        cx = (px0 + px1) // 2
        c.px(cx, 38, yel[5])  # brass drawer pull
        c.px(cx, 39, yel[3])
    # Carved bracket feet (y=42..44) with open floor shadow between feet
    for fx0, fx1 in [(3, 8), (21, 25), (38, 43)]:
        c.rect(fx0, 42, fx1, 44, dkw[0])
        c.rect(fx0 + 1, 42, fx1 - 1, 43, wod[3])
        c.px(fx0 + 1, 42, ced[4])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-cor-stone-bn (3x2 = 48x32, Class A)
# Heavy carved limestone hallway bench with gothic arch leg cutouts and velvet cushion.
# ---------------------------------------------------------------------------
def make_cor_stone_bn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    cre = R["cream"]
    pav = R["pavement"]
    red = R["red"]
    mapl = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    mos = R["moss"]

    # --- 3/4 Top Plane: Carved Limestone Seat Slab (x=2..45, y=6..15) ---
    c.rect(2, 6, 45, 18, stn[0])
    c.rect(3, 7, 44, 14, stn[5])
    c.hline(3, 44, 6, cre[5])   # sunlit rear stone bevel
    c.vline(3, 7, 14, con[6])   # sunlit left stone rim
    c.vline(44, 7, 14, stn[3])  # shaded right stone rim
    # Exposed carved limestone end bolsters (x=3..6 and x=41..44)
    for ex in (4, 42):
        c.vline(ex, 8, 13, stn[4])
        c.px(ex, 10, stn[2])  # carved rosette hollow
        c.px(ex + 1, 10, cre[5])

    # --- Plush Tufted Crimson Velvet Cushion on Top Plane (x=6..41, y=5..14) ---
    c.rect(6, 5, 41, 14, mapl[0])
    c.px(6, 5, stn[5])
    c.px(41, 5, stn[5])
    # Plush crimson velvet top face + rich front velvet roll
    c.rect(7, 6, 40, 12, red[3])
    c.hline(8, 39, 6, red[4])   # top-left velvet sheen
    c.vline(7, 6, 12, red[4])
    c.hline(7, 40, 13, mapl[3])  # rounded front bolster roll
    # Gold braided piping border & 4 corner golden tassels
    c.hline(8, 39, 5, yel[3])
    c.hline(8, 39, 14, yel[3])
    for tx, ty in [(6, 6), (41, 6), (6, 14), (41, 14)]:
        c.px(tx, ty, yel[5])
    c.px(6, 15, ora[3])
    c.px(41, 15, ora[3])
    # 5 diamond button-tufting dimples with golden buttons
    for bx in (11, 17, 23, 29, 35):
        c.px(bx, 9, mapl[1])
        c.px(bx, 10, yel[4])     # gold tuft button
        c.px(bx - 1, 9, red[5])  # puffed velvet highlight
        c.px(bx + 1, 10, mapl[2])
        c.px(bx, 8, red[2])
        c.px(bx, 11, red[2])

    # --- Carved Limestone Front Apron Frieze (y=15..18) ---
    c.hline(3, 44, 15, con[6])  # crisp front stone lip highlight
    for fx in range(3, 45):
        # Carved gothic trefoil dentil frieze
        c.px(fx, 16, stn[5] if fx % 3 != 0 else stn[2])
        c.px(fx, 17, stn[3] if fx % 3 != 1 else stn[1])
    c.hline(3, 44, 18, stn[0])

    # --- Three Heavy Carved Limestone Piers + Twin Pointed Gothic Arch Cutouts (y=19..28) ---
    piers = [(4, 11), (20, 27), (36, 43)]
    for px0, px1 in piers:
        c.rect(px0, 19, px1, 28, stn[0])
        c.rect(px0 + 1, 19, px1 - 1, 25, stn[4])
        c.vline(px0 + 1, 19, 25, con[6])  # sunlit left pier edge
        c.vline(px1 - 1, 19, 25, stn[2])
        # Recessed gothic panel on each pier
        c.frame(px0 + 2, 20, px1 - 2, 24, stn[2])
        # Stepped flared stone foot (y=26..28)
        c.rect(px0 - 1, 26, px1 + 1, 28, stn[0])
        c.hline(px0, px1, 26, con[5])
        c.hline(px0, px1, 27, stn[3])

    # Twin Pointed Gothic Arch Spandrels & 3/4 Inner Stone Depth (x=12..19 and x=28..35)
    for ax0, ax1 in [(12, 19), (28, 35)]:
        # Upper arch spandrel stones curving to pointed apex at y=19
        c.hline(ax0, ax1, 19, stn[2])
        c.hline(ax0, ax0 + 2, 20, stn[3])
        c.hline(ax1 - 2, ax1, 20, stn[2])
        c.hline(ax0, ax0 + 1, 21, stn[2])
        c.hline(ax1 - 1, ax1, 21, stn[1])
        c.px(ax0, 22, stn[0])
        c.px(ax1, 22, stn[0])
        # 3/4 inner thickness of left pier visible inside the arch cutout!
        c.vline(ax0, 23, 26, stn[2])
        c.vline(ax0 + 1, 23, 26, stn[1])

    # Subtle moss fleck on lower stone pier
    c.px(5, 27, mos[3])
    c.px(37, 27, mos[2])

    # Soft corridor ground contact shadow beneath piers & through open arches
    c.shadow_under(4, 46, 27, 29, pav[0])
    c.shadow_under(6, 45, 30, 30, pav[1])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-cor-pedestal (2x3 = 32x48, Class A)
# Pale carved marble bust of an ancient founder wizard atop a fluted stone column.
# ---------------------------------------------------------------------------
def make_cor_pedestal() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    yel = R["yellow"]

    # Soft bottom-right ground contact shadow
    c.rect(6, 43, 28, 45, pav[0])
    c.hline(8, 27, 46, pav[1])

    # --- 3/4 Pedestal Abacus Top Plane (x=5..26, y=19..26) ---
    # Drawn before bust socle so the round marble base sits naturally atop the flat plane!
    c.rect(5, 19, 26, 26, stn[0])
    c.rect(6, 20, 25, 24, con[5])
    c.hline(6, 25, 20, con[6])
    c.vline(6, 20, 24, con[6])
    # Cast shadow of marble bust falling onto right side of flat top plane
    c.rect(17, 21, 24, 24, stn[3])
    c.hline(6, 25, 25, con[6])  # crisp front abacus lip
    c.hline(6, 16, 26, stn[4])
    c.hline(17, 25, 26, stn[2])

    # --- Pale Carved Marble Founder Wizard Bust (x=8..23, y=2..23) ---
    # Soft marble dark-ramp contour (whi[0] / cwh[0] — luminous classical marble)
    # Turned circular marble socle stem resting on center of 3/4 pedestal top (y=19..23)
    c.rect(11, 20, 20, 23, cwh[0])
    c.rect(12, 20, 19, 22, whi[4])
    c.hline(12, 16, 22, whi[6])
    c.hline(17, 19, 22, cwh[2])

    # Classical draped marble shoulders & robe chest (x=8..23, y=13..20)
    shoulder_spans = {
        13: (10, 21),
        14: (8, 23),
        15: (8, 23),
        16: (8, 23),
        17: (9, 22),
        18: (10, 21),
        19: (11, 20),
    }
    for sy, (sx0, sx1) in shoulder_spans.items():
        c.hline(sx0, sx1, sy, cwh[0])
        c.hline(sx0 + 1, 15, sy, whi[5])
        c.hline(16, sx1 - 1, sy, whi[3])
        c.px(sx0 + 1, sy, whi[6])  # top-left sunlit marble shoulder
        c.px(sx1 - 1, sy, cwh[2])
    # Carved marble robe lapel folds
    for rx, ry in [(10, 15), (11, 16), (12, 17), (20, 15), (19, 16), (18, 17)]:
        c.px(rx, ry, cwh[2] if rx > 15 else whi[3])
        c.px(rx - 1 if rx < 15 else rx - 1, ry, whi[6] if rx < 15 else whi[4])

    # Head, Medieval Founder Cap/Circlet & Flowing Sculpted Beard (x=11..20, y=2..19)
    c.rect(12, 2, 19, 4, cwh[0])
    c.rect(11, 4, 20, 12, cwh[0])
    # Draped medieval scholar cap (y=3..6) + laureate circlet fillet (y=6)
    c.rect(13, 3, 18, 5, whi[5])
    c.hline(13, 16, 3, whi[6])
    c.hline(12, 19, 5, whi[4])
    c.hline(12, 19, 6, cre[4])  # subtle antique-marble circlet band
    c.px(13, 6, cre[6])
    # Sculpted noble face (y=7..11)
    c.rect(12, 7, 19, 11, whi[5])
    c.vline(12, 7, 11, whi[6])
    c.vline(19, 7, 11, cwh[3])
    # Carved marble eye hollows & nose bridge
    c.px(13, 8, cwh[1])
    c.px(14, 8, cwh[2])
    c.px(17, 8, cwh[1])
    c.px(18, 8, cwh[2])
    c.vline(15, 8, 10, whi[6])  # sunlit marble nose bridge
    c.px(16, 10, cwh[2])
    # Flowing carved wizard beard & mustache (x=12..19, y=11..19)
    beard_spans = {
        11: (12, 19),
        12: (12, 19),
        13: (12, 19),
        14: (12, 19),
        15: (13, 18),
        16: (13, 18),
        17: (13, 18),
        18: (14, 17),
        19: (15, 16),
    }
    for by, (bx0, bx1) in beard_spans.items():
        for bx in range(bx0, bx1 + 1):
            # Vertical wavy marble beard curls
            if bx in (13, 15):
                col = whi[6]
            elif bx in (14, 17):
                col = cwh[3]
            elif bx == 16:
                col = whi[5]
            else:
                col = whi[3]
            c.px(bx, by, col)
    # Mustache arch
    c.px(14, 11, whi[6])
    c.px(15, 11, cwh[2])
    c.px(16, 11, whi[5])

    # --- Pedestal Dado with Brass Founder Nameplate & Fluted Column (y=27..44) ---
    c.rect(7, 27, 24, 31, stn[0])
    c.rect(8, 28, 23, 30, stn[3])
    c.hline(8, 23, 27, stn[1])
    c.vline(8, 28, 30, con[5])
    # Gleaming brass nameplate (x=11..20, y=28..30)
    c.rect(11, 28, 20, 30, yel[1])
    c.hline(12, 19, 29, yel[4])
    c.px(12, 29, cre[6])
    c.px(15, 29, yel[2])
    c.px(17, 29, yel[2])

    # Fluted stone column shaft (x=7..24, y=32..39)
    c.rect(7, 32, 24, 39, stn[0])
    shaft_cols = [
        (8, con[5]), (9, stn[4]), (10, con[6]), (11, stn[3]),
        (12, stn[4]), (13, con[6]), (14, stn[2]), (15, stn[3]),
        (16, stn[4]), (17, stn[2]), (18, stn[1]), (19, stn[2]),
        (20, stn[3]), (21, stn[1]), (22, stn[1]), (23, con[1]),
    ]
    for sx, scol in shaft_cols:
        c.vline(sx, 32, 39, scol)
    c.hline(8, 17, 35, stn[2])
    c.hline(18, 23, 35, stn[0])

    # Stepped 3/4 Stone Plinth Base (x=5..26, y=40..44)
    c.rect(5, 40, 26, 44, stn[0])
    c.hline(6, 25, 40, con[5])
    c.hline(6, 18, 41, con[6])
    c.hline(19, 25, 41, stn[4])
    c.rect(6, 42, 15, 43, stn[4])
    c.rect(16, 42, 25, 43, stn[2])
    c.vline(16, 42, 43, stn[1])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-cor-clock-wall (2x2 = 32x32, Class A, hang=True)
# Large ornate dark-iron and gold Roman-numeral castle wall clock.
# ---------------------------------------------------------------------------
def make_cor_clock_wall() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    kin = R["kinari"]
    nav = R["navy"]
    ink = R["ink"]
    pav = R["pavement"]

    # Subtle bottom-right wall shadow behind round case & lower bracket
    c.ellipse(17.0, 16.5, 11.8, 11.8, pav[1])
    c.rect(12, 26, 21, 30, pav[1])

    # Ornate Gothic wrought-iron corner scroll spandrels
    for sx, sy in [
        (5, 5), (6, 4), (4, 6),
        (26, 5), (25, 4), (27, 6),
        (5, 24), (6, 25), (4, 23),
        (26, 24), (25, 25), (27, 23),
    ]:
        c.px(sx, sy, kur[1])
    for gx, gy in [(5, 5), (26, 5), (5, 24), (26, 24)]:
        c.px(gx, gy, yel[3])

    # Top Gothic iron crest spire & golden fleur-de-lis finial (y=1..4)
    c.rect(14, 2, 17, 4, kur[0])
    c.vline(15, 1, 3, yel[5])
    c.vline(16, 1, 3, yel[3])
    c.px(13, 3, yel[4])
    c.px(18, 3, yel[3])

    # Lower arched pendulum window bracket (x=11..20, y=25..30)
    c.rect(11, 25, 20, 29, kur[0])
    c.hline(13, 18, 30, kur[0])
    c.rect(13, 26, 18, 28, nav[0])  # dark glazed aperture
    c.rect(15, 27, 16, 28, yel[5])  # swinging golden pendulum bob
    c.px(15, 26, yel[3])
    c.px(15, 27, cre[6])

    # --- Multi-Ring Circular Clock Case centered at (15.5, 15.0) ---
    cx, cy = 15.5, 15.0
    for y in range(3, 28):
        for x in range(3, 29):
            dist = math.hypot(x - cx, y - cy)
            if dist <= 11.8:
                top_left = (x - cx) + (y - cy) < 0
                if dist > 10.8:
                    # Outer dark iron contour
                    c.px(x, y, kur[0])
                elif dist > 9.4:
                    # Heavy wrought-iron bezel with 3/4 rim sheen
                    c.px(x, y, stl[3] if top_left else kur[1])
                elif dist > 8.1:
                    # Gleaming gilded brass inner ring
                    if (x - cx) + (y - cy) < -6:
                        c.px(x, y, cre[6])
                    elif top_left:
                        c.px(x, y, yel[4])
                    else:
                        c.px(x, y, yel[2] if dist < 8.8 else ora[2])
                else:
                    # Aged ivory/parchment dial face with 3/4 inner rim shadow
                    if dist > 7.1 and top_left:
                        c.px(x, y, cre[3])  # inner bezel recess shadow
                    elif (x + y) % 5 == 0:
                        c.px(x, y, kin[5])
                    else:
                        c.px(x, y, cre[6] if not top_left else cre[5])

    # 4 cardinal gilded bosses on the outer wrought-iron bezel
    for bx, by in [(15, 4), (16, 4), (15, 26), (16, 26), (5, 15), (26, 15)]:
        c.px(bx, by, yel[5] if bx <= 16 and by <= 15 else yel[3])

    # Inner golden filigree ring & starry midnight-blue center rosette
    for y in range(11, 20):
        for x in range(11, 21):
            d = math.hypot(x - cx, y - cy)
            if 3.5 <= d <= 4.4:
                c.px(x, y, yel[3])
            elif d < 2.3:
                c.px(x, y, nav[2])

    # Crisp Roman-Numeral Hour Markers (XII, III, VI, IX + intermediate ticks)
    # XII (top)
    c.vline(14, 8, 9, ink[0])
    c.vline(16, 8, 9, ink[0])
    c.vline(17, 8, 9, ink[0])
    # III (right)
    c.hline(21, 22, 14, ink[0])
    c.hline(21, 22, 16, ink[0])
    # VI (bottom)
    c.vline(15, 21, 22, ink[0])
    c.vline(17, 21, 22, ink[0])
    # IX (left)
    c.hline(9, 10, 14, ink[0])
    c.hline(9, 10, 16, ink[0])
    # Intermediate Roman ticks (1, 2, 4, 5, 7, 8, 10, 11)
    for tx, ty in [(19, 9), (21, 11), (21, 18), (19, 20), (12, 20), (10, 18), (10, 11), (12, 9)]:
        c.px(tx, ty, ink[1])

    # Gothic Spade Clock Hands (~10:10) + Golden Center Pin
    # Hour hand -> 10 o'clock
    for hx, hy in [(14, 14), (13, 13), (12, 13), (11, 12)]:
        c.px(hx, hy, kur[0])
    # Minute hand -> 2 o'clock
    for mx, my in [(17, 14), (18, 13), (19, 12), (20, 11), (21, 11)]:
        c.px(mx, my, kur[0])
    # Center brass boss
    c.rect(15, 14, 16, 15, yel[5])
    c.px(15, 14, cre[6])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-cor-coat-rack (1x3 = 16x48, Class A)
# Turned dark-wood hall stand hung with a black wizard cloak and pointed hat.
# ---------------------------------------------------------------------------
def make_cor_coat_rack() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    nav = R["navy"]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    mapl = R["maple"]
    stl = R["steel"]
    pav = R["pavement"]
    asp = R["asphalt"]
    cre = R["cream"]

    # Soft bottom-right ground contact shadow
    c.rect(3, 43, 14, 45, pav[0])
    c.hline(4, 13, 46, pav[1])
    c.rect(11, 42, 14, 44, asp[0])

    # --- 3/4 Turned Dark-Wood Umbrella Drip-Stand Base (x=2..13, y=38..44) ---
    c.rect(3, 39, 12, 43, dkw[0])
    # Visible 3/4 elliptical wooden ring & metal drip tray (y=39..41)
    c.hline(4, 11, 39, wod[5])
    c.hline(4, 11, 40, stl[3])  # gleaming pewter drip pan
    c.px(5, 40, stl[5])
    c.hline(4, 11, 41, wod[3])
    # Splayed tripod carved claw feet (y=42..44)
    for fx0, fx1 in [(2, 4), (7, 8), (11, 13)]:
        c.rect(fx0, 42, fx1, 44, dkw[0])
        c.px(fx0 + (1 if fx1 > fx0 else 0), 42, wod[4])

    # Turned dark-walnut central pole (x=7..9, y=11..40)
    c.vline(7, 11, 40, wod[4])
    c.vline(8, 11, 40, dkw[3])
    c.vline(9, 11, 40, dkw[0])
    # Turned wooden baluster rings along lower visible pole
    for ry in (34, 37):
        c.hline(7, 9, ry, ced[4])

    # 3/4 Brass Umbrella Hoop & Tucked Burgundy Wizard Umbrella (x=8..13, y=25..41)
    c.hline(8, 13, 30, yel[4])
    c.px(13, 31, yel[2])
    # Curved carved wood J-handle (y=25..28)
    c.hline(11, 13, 25, ced[5])
    c.px(13, 26, ced[4])
    c.vline(11, 26, 29, wod[4])
    # Rolled pleated burgundy umbrella canopy (x=10..12, y=29..39)
    c.vline(10, 31, 39, mapl[3])
    c.vline(11, 31, 39, mapl[1])
    c.vline(12, 31, 38, dkw[0])
    c.hline(10, 11, 34, yel[4])  # brass umbrella strap button
    c.px(11, 40, yel[4])         # brass ferrule tip

    # Exposed right-hand curved brass coat hook at top (x=10..13, y=11..14)
    c.px(10, 13, yel[4])
    c.px(11, 13, yel[4])
    c.px(12, 12, yel[5])
    c.px(12, 11, cre[6])

    # --- Draped Black/Charcoal Wizard Cloak (x=2..10, y=13..36) ---
    cloak_spans = {
        13: (5, 9),
        14: (4, 9),
        15: (4, 9),
        16: (3, 9),
        17: (3, 9),
        18: (3, 9),
        19: (3, 9),
        20: (3, 10),
        21: (3, 10),
        22: (3, 10),
        23: (3, 10),
        24: (2, 10),
        25: (2, 10),
        26: (2, 10),
        27: (2, 10),
        28: (2, 10),
        29: (2, 9),
        30: (2, 9),
        31: (2, 9),
        32: (2, 9),
        33: (2, 9),
        34: (3, 9),
        35: (3, 8),
        36: (4, 6),
    }
    for cy, (cx0, cx1) in cloak_spans.items():
        for cx in range(cx0, cx1 + 1):
            if cx == cx0 or cx == cx1:
                col = kur[0]
            elif cx in (4, 7):
                col = kur[3] if cy < 28 else kur[2]  # sunlit wool pleat ridges
            elif cx == 5:
                col = nav[1]  # midnight-indigo fabric undertone
            elif cx == 6:
                col = kur[1]  # deep drapery fold valley
            else:
                col = kur[2]
            c.px(cx, cy, col)
        # Sunlit left shoulder highlight
        if 15 <= cy <= 25:
            c.px(cx0 + 1, cy, kur[4])
    # Velvet crimson inner collar glimpse & golden cloak clasp at neck
    c.px(6, 14, mapl[3])
    c.px(7, 14, yel[5])
    c.px(8, 15, mapl[2])
    # Scalloped bottom hem outline
    c.hline(4, 6, 36, kur[0])
    c.hline(7, 8, 35, kur[0])

    # --- Jaunty Pointed Wizard Hat Perched on Top (x=2..13, y=1..12) ---
    # Wide 3/4 elliptical brim (x=2..13, y=9..12) showing top brim plane
    c.hline(4, 11, 9, kur[0])
    c.hline(2, 13, 10, kur[0])
    c.hline(2, 13, 11, kur[0])
    c.hline(4, 11, 12, kur[0])
    c.hline(3, 12, 10, kur[3])  # visible 3/4 top brim surface
    c.hline(3, 8, 10, kur[4])   # sunlit left brim
    c.hline(4, 11, 11, nav[1])
    # Golden buckle band (y=8..9)
    c.hline(5, 10, 8, yel[3])
    c.rect(6, 8, 7, 9, yel[5])
    c.px(7, 8, ora[3])
    # Bent conical wizard crown curving slightly right (y=1..7)
    hat_cone = {
        7: (5, 10),
        6: (5, 10),
        5: (6, 10),
        4: (6, 11),
        3: (7, 11),
        2: (8, 12),
        1: (10, 12),
    }
    for hy, (hx0, hx1) in hat_cone.items():
        c.hline(hx0, hx1, hy, kur[0])
        if hx1 - hx0 >= 2:
            c.hline(hx0 + 1, hx1 - 1, hy, kur[2])
            c.px(hx0 + 1, hy, kur[4])  # top-left hat crease highlight
    c.px(7, 5, kur[1])  # wizard hat fold crease

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-cor-urn-plant (2x2 = 32x32, Class A)
# Carved stone classical urn overflowing with lush deep-green castle fern fronds.
# ---------------------------------------------------------------------------
def make_cor_urn_plant() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    soi = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]

    # Soft bottom-right ground contact shadow
    c.rect(8, 27, 27, 29, pav[0])
    c.hline(10, 26, 30, pav[1])

    # Back dark fern silhouette layer behind upper urn rim (y=4..14)
    c.ellipse(15.5, 9.5, 9.5, 5.5, fol[0])
    c.ellipse(15.5, 9.0, 8.0, 4.5, fol[1])

    # --- Classical Carved Stone Urn (x=5..26, y=12..29) ---
    # 3/4 Square stepped stone socle plinth (x=9..22, y=25..29)
    c.rect(9, 25, 22, 29, stn[0])
    c.hline(10, 21, 25, con[5])
    c.hline(10, 16, 26, con[6])
    c.hline(17, 21, 26, stn[4])
    c.rect(10, 27, 15, 28, stn[4])
    c.rect(16, 27, 21, 28, stn[2])
    c.px(10, 28, mos[2])
    c.px(11, 28, mos[3])

    # Narrow turned pedestal stem (x=12..19, y=22..24)
    c.rect(12, 22, 19, 24, stn[0])
    c.rect(13, 22, 15, 24, con[5])
    c.rect(16, 22, 18, 24, stn[2])
    c.hline(13, 18, 23, stn[3])

    # Gadrooned classical stone bowl & twin volute handles (y=13..21)
    bowl_spans = {
        13: (6, 25),
        14: (6, 25),
        15: (7, 24),
        16: (7, 24),
        17: (8, 23),
        18: (8, 23),
        19: (9, 22),
        20: (10, 21),
        21: (11, 20),
    }
    for by, (bx0, bx1) in bowl_spans.items():
        c.hline(bx0, bx1, by, stn[0])
        for bx in range(bx0 + 1, bx1):
            # Gadrooned vertical carved ribs shaded left-to-right
            if bx < 12:
                col = con[6] if bx % 2 == 0 else stn[5]
            elif bx < 17:
                col = con[5] if bx % 2 == 0 else stn[3]
            else:
                col = stn[3] if bx % 2 == 0 else stn[1]
            c.px(bx, by, col)

    # Twin carved scroll handles on left (x=5..7) & right (x=24..26)
    c.rect(5, 15, 6, 18, stn[0])
    c.vline(5, 16, 17, con[6])
    c.px(6, 15, con[5])
    c.rect(25, 15, 26, 18, stn[0])
    c.vline(25, 16, 17, stn[3])

    # 3/4 Elliptical Urn Rim & Dark Soil Bed (x=6..25, y=12..15)
    c.hline(7, 24, 12, stn[0])
    c.hline(7, 24, 13, soi[0])
    c.hline(8, 23, 14, soi[1])
    c.hline(7, 17, 15, con[6])  # sunlit front-left egg-and-dart stone lip
    c.hline(18, 24, 15, stn[4])

    # --- Helper to draw feathery pinnate fern fronds ---
    def draw_frond(pts: list[tuple[int, int]], spine_c, leaf_hi, leaf_lo, horizontal: bool = True) -> None:
        for i, (fx, fy) in enumerate(pts):
            c.px(fx, fy, spine_c)
            if i % 2 == 1 and i < len(pts) - 1:
                if horizontal:
                    c.px(fx, fy - 1, leaf_hi)
                    c.px(fx, fy + 1, leaf_lo)
                else:
                    c.px(fx - 1, fy, leaf_hi)
                    c.px(fx + 1, fy, leaf_lo)

    # Side & back arching fronds (rich mid/deep emerald greens)
    # Far-left cascading frond
    draw_frond(
        [(11, 11), (9, 11), (7, 11), (5, 12), (4, 13), (3, 14), (2, 16)],
        fol[4], fol[5], fol[1], horizontal=True,
    )
    # Upper-left sunlit frond
    draw_frond(
        [(13, 10), (11, 8), (9, 7), (7, 6), (5, 6), (4, 7)],
        fol[5], fol[6], fol[2], horizontal=True,
    )
    # Far-right arching frond
    draw_frond(
        [(20, 11), (22, 11), (24, 11), (26, 12), (27, 13), (28, 15), (29, 16)],
        grn[3], fol[4], fol[0], horizontal=True,
    )
    # Upper-right frond
    draw_frond(
        [(18, 10), (20, 8), (22, 7), (24, 6), (26, 7), (27, 8)],
        fol[4], grn[4], mid[1], horizontal=True,
    )
    # Crown center-left & center-right tall fronds + curled fiddleheads (y=2..10)
    draw_frond(
        [(14, 10), (13, 8), (12, 6), (11, 4), (10, 3), (9, 3)],
        fol[5], fol[6], grn[2], horizontal=False,
    )
    draw_frond(
        [(17, 10), (18, 8), (19, 6), (20, 4), (21, 3), (22, 4)],
        grn[4], fol[5], fol[1], horizontal=False,
    )
    # Central upright fiddlehead shoot
    for fx, fy, fc in [(15, 9, fol[4]), (15, 7, fol[5]), (15, 5, fol[6]), (16, 3, fol[6]), (17, 3, mos[5]), (17, 4, fol[5])]:
        c.px(fx, fy, fc)

    # Front overhanging fern fronds cascading OVER the stone rim (y=12..20) + cast leaf shadows!
    # Leaf shadows on stone urn belly first
    for sx, sy in [(10, 18), (11, 19), (12, 20), (19, 18), (20, 19)]:
        c.px(sx, sy, stn[1])
    # Front-left drooping frond
    draw_frond(
        [(13, 12), (12, 13), (11, 15), (10, 16), (9, 18), (8, 19)],
        fol[4], fol[6], fol[0], horizontal=False,
    )
    # Front-center short lush tuft
    draw_frond(
        [(16, 12), (16, 14), (15, 16), (15, 17)],
        grn[4], fol[5], fol[1], horizontal=False,
    )
    # Front-right drooping frond
    draw_frond(
        [(19, 12), (20, 13), (21, 15), (22, 16), (23, 18)],
        grn[3], fol[4], fol[0], horizontal=False,
    )

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-cor-stone-rug (2x4 = 32x64, Class C, decal=True)
# Walkable vertical midnight-blue hall runner carpet with woven gold geometric border.
# ---------------------------------------------------------------------------
def make_cor_stone_rug() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    strw = R["straw"]
    mapl = R["maple"]
    cre = R["cream"]

    # Flat walkable runner footprint: x=3..28, y=1..62
    # Top & bottom knotted golden fringe tassels (y=1..2 and y=61..62)
    for x in range(4, 28):
        if x % 2 == 0:
            c.px(x, 1, yel[4] if x % 4 == 0 else strw[3])
            c.px(x, 2, yel[3])
            c.px(x, 61, yel[3])
            c.px(x, 62, yel[4] if x % 4 == 0 else strw[2])
        else:
            c.px(x, 2, strw[2])
            c.px(x, 61, strw[1])

    # Main woven carpet rectangle (x=3..28, y=3..60)
    # 1px flat cloth selvedge edge (top/left slightly lit, bottom/right soft dark navy bevel)
    c.rect(3, 3, 28, 60, nav[0])
    c.hline(3, 27, 3, nav[2])
    c.vline(3, 3, 59, nav[2])

    # Thin burgundy-crimson inner piping border (x=4..27, y=4..59)
    c.frame(4, 4, 27, 59, mapl[2])
    c.hline(4, 26, 4, mapl[3])
    c.vline(4, 4, 58, mapl[3])

    # --- Woven Gold Geometric Fretwork Border Band (x=5..26, y=5..58, 4px thick) ---
    c.rect(5, 5, 26, 58, nav[1])
    # Outer & inner gold border rails
    c.frame(5, 5, 26, 58, yel[3])
    c.hline(5, 25, 5, yel[4])
    c.vline(5, 5, 57, yel[4])
    c.frame(8, 8, 23, 55, yel[3])

    # Repeating Greek-key / Gothic meander motif inside the 2px middle track (6..7 / 24..25)
    # Left & Right vertical geometric borders (y=9..54)
    for y in range(9, 55):
        m = (y - 9) % 6
        if m in (0, 1):
            c.px(6, y, yel[5])
            c.px(7, y, nav[0])
            c.px(24, y, nav[0])
            c.px(25, y, yel[4])
        elif m == 2:
            c.px(6, y, yel[4])
            c.px(7, y, yel[4])
            c.px(24, y, yel[4])
            c.px(25, y, yel[3])
        elif m in (3, 4):
            c.px(6, y, nav[0])
            c.px(7, y, yel[4])
            c.px(24, y, yel[4])
            c.px(25, y, nav[0])
        else:
            c.px(6, y, yel[3])
            c.px(7, y, yel[3])
            c.px(24, y, yel[3])
            c.px(25, y, yel[3])

    # Top & Bottom horizontal geometric borders (x=9..22, y=6..7 and y=56..57)
    for x in range(9, 23):
        m = (x - 9) % 6
        for ty0 in (6, 56):
            if m in (0, 1):
                c.px(x, ty0, yel[4])
                c.px(x, ty0 + 1, nav[0])
            elif m == 2:
                c.px(x, ty0, yel[4])
                c.px(x, ty0 + 1, yel[3])
            elif m in (3, 4):
                c.px(x, ty0, nav[0])
                c.px(x, ty0 + 1, yel[4])
            else:
                c.px(x, ty0, yel[3])
                c.px(x, ty0 + 1, yel[3])

    # 4 Ornate Golden Corner Rosettes (5..8 x 5..8 etc.)
    for cx0, cy0 in [(5, 5), (23, 5), (5, 55), (23, 55)]:
        c.rect(cx0, cy0, cx0 + 3, cy0 + 3, yel[3])
        c.rect(cx0 + 1, cy0 + 1, cx0 + 2, cy0 + 2, mapl[3])
        c.px(cx0 + 1, cy0 + 1, yel[5])

    # --- Midnight-Blue Plush Woven Field (x=9..22, y=9..54) ---
    for y in range(9, 55):
        for x in range(9, 23):
            # Fine woven wool pile dither
            if (x + y) % 4 == 0:
                c.px(x, y, nav[2])
            elif (x - y) % 7 == 0:
                c.px(x, y, blu[0])
            else:
                c.px(x, y, nav[1])
    # Subtle inner royal-blue & antique-gold pinstripe frame
    c.frame(10, 10, 21, 53, nav[3])
    for py in range(12, 52, 4):
        c.px(10, py, strw[2])
        c.px(21, py, strw[2])

    # Helper for woven Gothic diamond medallions along center runner axis (cx=15.5)
    def draw_medallion(cy_top: int, big: bool) -> None:
        # Symmetric 2px-center diamond at x=15..16
        rad = 4 if big else 3
        for dy in range(-rad, rad + 1):
            y = cy_top + dy
            span = rad - abs(dy)
            x0 = 15 - span
            x1 = 16 + span
            for x in range(x0, x1 + 1):
                edge = (x == x0 or x == x1)
                if edge:
                    c.px(x, y, yel[4] if dy <= 0 else yel[3])
                elif abs(dy) <= 1 and 14 <= x <= 17:
                    if x in (15, 16) and dy == 0:
                        c.px(x, y, cre[5] if big else yel[5])
                    else:
                        c.px(x, y, mapl[3] if big else blu[4])
                else:
                    c.px(x, y, blu[3] if big else nav[3])
        # Cardinal gold fleur points outside diamond
        c.hline(15, 16, cy_top - rad - 1, yel[4])
        c.hline(15, 16, cy_top + rad + 1, yel[3])
        c.px(15 - rad - 1, cy_top, yel[4])
        c.px(16 + rad + 1, cy_top, yel[3])

    draw_medallion(17, big=False)
    draw_medallion(31, big=True)
    draw_medallion(46, big=False)

    # Golden filigree spine knots linking medallions at y=24 and y=39
    for ky in (24, 39):
        c.hline(15, 16, ky, yel[4])
        c.px(14, ky, strw[3])
        c.px(17, ky, strw[3])
        c.hline(15, 16, ky - 1, nav[4])
        c.hline(15, 16, ky + 1, nav[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-cor-arch-win", 2, 3, "Class A (hang)", make_cor_arch_win),
    ("wz-w01-cor-torch-br", 1, 2, "Class A (hang)", make_cor_torch_br),
    ("wz-w01-cor-pillar", 2, 3, "Class A", make_cor_pillar),
    ("wz-w01-cor-trophy-cs", 3, 3, "Class A", make_cor_trophy_cs),
    ("wz-w01-cor-stone-bn", 3, 2, "Class A", make_cor_stone_bn),
    ("wz-w01-cor-pedestal", 2, 3, "Class A", make_cor_pedestal),
    ("wz-w01-cor-clock-wall", 2, 2, "Class A (hang)", make_cor_clock_wall),
    ("wz-w01-cor-coat-rack", 1, 3, "Class A", make_cor_coat_rack),
    ("wz-w01-cor-urn-plant", 2, 2, "Class A", make_cor_urn_plant),
    ("wz-w01-cor-stone-rug", 2, 4, "Class C (decal)", make_cor_stone_rug),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> dict[str, int]:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    av = len(alphas - {0, 255})
    assert av == 0, f"{name}: non-binary alpha {alphas}"

    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"

    pv = 0
    pure_black = 0
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            pure_black += int(np.sum((opaque[:, 0] == 0) & (opaque[:, 1] == 0) & (opaque[:, 2] == 0)))
        if rgb not in allowed_rgbs:
            pv += int(np.sum((opaque[:, 0] == r) & (opaque[:, 1] == g) & (opaque[:, 2] == b)))
    assert pure_black == 0, f"{name}: pure #000000 pixel count={pure_black}!"
    assert pv == 0, f"{name}: off-palette RGB count={pv}!"
    return {
        "opaque_px": int(len(opaque)),
        "unique_colors": int(len(np.unique(opaque, axis=0))),
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 310, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Wizarding Academy - Batch w01_b09 Castle Corridor, Arch Window, Torch & Pillar (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (supports up to h=4 -> 256px clear of footer)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]], allowed_rgbs: set[tuple[int, int, int]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_items = cat["batches"]["w01_b09"]["items"]
    assert len(batch_items) == 10 and len(generated) == 10, "Must have exactly 10 items"
    gen_map = {item_id: (wt, ht, p) for item_id, wt, ht, _, p in generated}
    for spec in batch_items:
        iid = spec["id"]
        assert iid in gen_map, f"Missing catalog item {iid}"
        wt, ht, png_path = gen_map[iid]
        assert (wt, ht) == (spec["w"], spec["h"]), f"{iid}: tile size mismatch {(wt, ht)} != {(spec['w'], spec['h'])}"
        assert png_path.is_file(), f"Missing PNG file: {png_path}"
        with Image.open(png_path) as im:
            assert im.mode == "RGBA", f"{iid}: expected RGBA mode, got {im.mode}"
            assert im.size == (spec["w"] * 16, spec["h"] * 16), f"{iid}: pixel size {im.size} != {(spec['w']*16, spec['h']*16)}"
            arr = np.array(im, dtype=np.uint8)
            verify_buffer_strict(iid, arr, allowed_rgbs)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        stats = verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"OK {out_path.name:26s} | {canvas.w:2d}x{canvas.h:2d}px ({wt}x{ht}) | "
            f"opaque={stats['opaque_px']:4d} colors={stats['unique_colors']:2d} "
            f"pv={stats['pv']} av={stats['av']} pure_black={stats['pure_black']}"
        )

    build_preview_4x(generated)
    verify_against_catalog(generated, allowed_rgbs)
    print(f"VERIFIED ALL 10 PNGs + {PREVIEW_PATH.name} (pv=0, av=0, pure_black=0)")


if __name__ == "__main__":
    main()
