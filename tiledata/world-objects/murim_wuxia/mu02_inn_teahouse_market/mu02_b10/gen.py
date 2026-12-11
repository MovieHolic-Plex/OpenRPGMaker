#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b10.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b10
Title: 비무대회 특설 무대·관중석·영웅방 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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


def draw_vermilion_post(c: Canvas, x0: int, y_top: int, y_bot: int, w: int = 6) -> None:
    """Render a 3/4 cylindrical vermilion tournament pillar with gilded lotus cap & stone drum shoe."""
    dwd = R["darkwood"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    stn = R["stone"]
    kur = R["kuro"]

    x1 = x0 + w - 1
    # Stone drum plinth base (last 4 rows)
    c.rect(x0 - 1, y_bot - 3, x1 + 1, y_bot, kur[0])
    c.hline(x0, x1, y_bot - 3, stn[5])
    c.hline(x0, x1, y_bot - 2, stn[4])
    c.hline(x0, x1, y_bot - 1, stn[2])
    c.px(x0, y_bot - 2, stn[6])

    # Vermilion lacquered shaft
    for y in range(y_top + 4, y_bot - 3):
        c.px(x0, y, dwd[0])
        c.px(x0 + 1, y, red[3])
        c.px(x0 + 2, y, brk[5] if y % 6 != 0 else red[4])  # specular lacquer highlight
        if w >= 6:
            c.px(x0 + 3, y, red[2])
            c.px(x0 + 4, y, red[1])
        elif w == 5:
            c.px(x0 + 3, y, red[1])
        c.px(x1, y, dwd[0])

    # Coiled gold dragon-band collar near top and bottom of shaft
    for cy in (y_top + 6, y_bot - 6):
        if y_top + 4 < cy < y_bot - 3:
            c.hline(x0 + 1, x1 - 1, cy, org[4])
            c.px(x0 + 1, cy, org[5])
            c.px(x1 - 1, cy, org[2])

    # Gilded lotus / dragon-cloud finial cap (top 4 rows)
    c.rect(x0, y_top + 1, x1, y_top + 4, dwd[0])
    c.hline(x0 + 1, x1 - 1, y_top + 3, org[3])
    c.hline(x0 + 1, x1 - 1, y_top + 2, org[4])
    c.hline(x0 + 1, x1 - 1, y_top + 1, org[5])
    c.hline(x0 + 1, x1 - 1, y_top, dwd[0])
    if w >= 6:
        c.px(x0 + 2, y_top, org[5])
        c.px(x0 + 3, y_top, org[4])


# ---------------------------------------------------------------------------
# 1. mu-w02-trn-stag — 64x48px (4x3, Class A)
# 비무대회 붉은 기둥·용무늬 중앙 단상 — Elevated timber martial tournament stage
# corner with vermilion posts and carved trim.
# ---------------------------------------------------------------------------
def make_trn_stag() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]
    mapl = R["maple"]
    org = R["orange"]
    stn = R["stone"]
    crm = R["cream"]

    # Ground contact shadow across bottom plinth and corner posts
    c.rect(3, 44, 60, 46, kur[0])
    c.hline(5, 58, 46, kur[1])
    c.px(3, 46, None)
    c.px(60, 46, None)

    # --- 3/4 Elevated Tournament Stage Deck Top Plane (x=4..59, y=9..28) ---
    c.rect(4, 9, 59, 29, dwd[0])

    # Outer vermilion-lacquered timber curb frame around top deck
    c.rect(5, 10, 58, 28, red[2])
    c.hline(5, 58, 10, brk[5])  # sunlit top-back bevel
    c.hline(5, 58, 11, red[3])
    c.vline(5, 10, 28, brk[5])  # sunlit left bevel
    c.vline(6, 11, 27, red[3])
    c.hline(6, 57, 27, red[2])
    c.hline(5, 58, 28, red[1])
    c.vline(58, 11, 28, red[1])

    # Gold corner fretwork brackets inlaid into deck perimeter
    for gx, gy in ((6, 11), (54, 11), (6, 24), (54, 24)):
        c.rect(gx, gy, gx + 3, gy + 2, org[4])
        c.px(gx, gy, org[5])
        c.px(gx + 3, gy + 2, org[2])

    # Inner arena hardwood floorboards (x=9..54, y=13..25)
    c.rect(8, 12, 55, 26, dwd[1])
    for y in range(13, 26):
        plank_row = (y - 13) // 3
        is_seam = (y - 13) % 3 == 2
        for x in range(9, 55):
            if is_seam:
                col = flw[2] if x < 34 else flw[1]
            else:
                joint = ((x + plank_row * 11) % 15 == 0)
                if joint:
                    col = flw[2]
                else:
                    light_bias = (55 - x) + (26 - y) * 2
                    if light_bias > 48:
                        col = ced[5] if (x + y) % 5 != 0 else cha[7]
                    elif light_bias > 26:
                        col = cha[6] if (x * 3 + y) % 7 != 0 else ced[4]
                    else:
                        col = flw[4] if (x + y) % 4 != 0 else cha[5]
            c.px(x, y, col)

    # Inlaid golden-crimson inner martial ring corner line on the stage deck
    c.hline(12, 53, 23, org[4])
    c.hline(12, 53, 22, red[3])
    c.vline(12, 14, 23, org[5])
    c.vline(13, 14, 22, red[3])
    c.rect(12, 21, 15, 23, org[5])
    c.px(13, 22, red[2])

    # Center partial martial medallion motif peeking on right-back of deck (x=31..45, y=14..20)
    c.ellipse(38.0, 17.0, 6.5, 3.0, org[3])
    c.ellipse(38.0, 17.0, 5.2, 2.1, red[2])
    c.ellipse(38.0, 17.0, 3.2, 1.3, cha[6])
    c.px(37, 17, org[5])
    c.px(38, 17, red[3])

    # --- Low Carved Vermilion Balustrade along Back-Left Corner (x=9..27, y=5..12) ---
    # Horizontal top rail connecting back-left corner post to mid-back post
    c.rect(10, 5, 26, 8, dwd[0])
    c.hline(10, 26, 6, brk[5])
    c.hline(10, 26, 7, red[2])
    # Carved cloud-lattice balusters under rail
    for bx in (13, 17, 21):
        c.rect(bx, 8, bx + 2, 11, dwd[1])
        c.vline(bx + 1, 8, 11, org[4])
    # Mid-back short bollard finial (x=25..29, y=3..12)
    draw_vermilion_post(c, 25, 3, 12, w=5)

    # --- Front Vertical Stage Elevation & Gilded Dragon Frieze (y=29..44) ---
    # Chiseled blue-grey granite foundation plinth (x=4..59, y=41..44)
    c.rect(4, 41, 59, 44, kur[0])
    for x in range(5, 59):
        is_joint = (x % 11 == 0)
        c.px(x, 41, stn[5] if not is_joint else stn[2])
        c.px(x, 42, stn[4] if not is_joint else stn[1])
        c.px(x, 43, stn[2] if not is_joint else stn[0])
    c.hline(5, 22, 41, stn[6])

    # Upper cornice beam under stage lip (x=9..54, y=29..32)
    c.rect(9, 29, 54, 32, dwd[0])
    c.hline(10, 53, 30, red[3])
    c.hline(10, 53, 31, red[1])
    for sx in range(12, 53, 4):
        c.px(sx, 30, org[5])  # brass cornice studs

    # Carved darkwood & burgundy frieze wall (x=9..54, y=32..41)
    c.rect(9, 32, 54, 41, dwd[0])
    # Left carved lattice bay (x=11..21, y=33..39)
    c.rect(11, 33, 21, 39, mapl[1])
    c.frame(11, 33, 21, 39, org[3])
    for lx in (13, 16, 19):
        c.px(lx, 35, org[4])
        c.px(lx, 36, red[3])
        c.px(lx, 37, org[3])

    # Right carved lattice bay (x=42..52, y=33..39)
    c.rect(42, 33, 52, 39, mapl[0])
    c.frame(42, 33, 52, 39, org[2])
    for lx in (44, 47, 50):
        c.px(lx, 35, org[4])
        c.px(lx, 36, red[2])
        c.px(lx, 37, org[2])

    # Central Grand Coiled-Dragon Relief Panel (용무늬 조각판, x=23..40, y=32..40)
    c.rect(23, 32, 40, 40, dwd[1])
    c.frame(23, 32, 40, 40, org[4])
    c.hline(24, 39, 32, org[5])
    c.rect(24, 33, 39, 39, mapl[0])
    # Sculpted golden S-coiling dragon relief + fiery pearl in center
    c.rect(31, 35, 32, 36, red[4])  # flaming pearl
    c.px(31, 35, crm[6])
    # Left dragon body coil & head facing center pearl
    dragon_pts_hi = [(25, 37), (26, 35), (27, 34), (28, 34), (29, 35), (29, 36), (34, 35), (35, 34), (36, 34), (37, 36)]
    dragon_pts_md = [(25, 38), (26, 36), (27, 37), (28, 38), (30, 37), (33, 37), (35, 37), (36, 38), (37, 37), (38, 35)]
    for dx, dy in dragon_pts_md:
        c.px(dx, dy, org[3])
    for dx, dy in dragon_pts_hi:
        c.px(dx, dy, org[5])

    # Small projecting stone & vermilion step block on right-center front? Keep central frieze clean
    # and place three iconic tall vermilion tournament corner/edge pillars!
    # 1) Tall Back-Left Corner Dragon Post (x=4..9, y=1..27)
    draw_vermilion_post(c, 4, 1, 15, w=6)
    # 2) Tall Front-Left Corner Pillar anchoring stage corner (x=4..9, y=17..45)
    draw_vermilion_post(c, 4, 17, 45, w=6)
    # Left rail connecting back-left post to front-left post (x=5..8, y=13..19)
    c.rect(5, 13, 8, 18, dwd[0])
    c.vline(6, 13, 18, brk[5])
    c.vline(7, 13, 18, red[2])
    # 3) Tall Front-Right Corner Pillar anchoring right front (x=54..59, y=17..45)
    draw_vermilion_post(c, 54, 17, 45, w=6)

    # Hanging crimson & gold tournament silk festoon between front posts (y=29..33)
    for x in range(10, 23):
        sag = 1 if 13 <= x <= 19 else 0
        c.px(x, 30 + sag, red[3])
        c.px(x, 31 + sag, org[4])
    for x in range(41, 54):
        sag = 1 if 44 <= x <= 50 else 0
        c.px(x, 30 + sag, red[2])
        c.px(x, 31 + sag, org[3])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-trn-rank — 64x48px (4x3, Class A)
# 천하제일 영웅방 대진표 대형 목재 판 — Grand tile-capped tournament bracket wall
# displaying brush-written fighter plaques.
# ---------------------------------------------------------------------------
def make_trn_rank() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    stn = R["stone"]
    crm = R["cream"]

    # Ground contact shadow beneath heavy granite pedestals and lower sill
    c.rect(4, 44, 59, 46, kur[0])
    c.hline(6, 57, 46, kur[1])

    # --- Twin Carved Granite Pedestal Feet (x=5..13 and x=50..58, y=38..45) ---
    for px0 in (5, 50):
        c.rect(px0, 38, px0 + 8, 45, kur[0])
        c.hline(px0 + 1, px0 + 7, 39, stn[5])
        c.hline(px0 + 1, px0 + 7, 40, stn[4])
        c.rect(px0 + 1, 41, px0 + 7, 44, stn[3])
        c.vline(px0 + 1, 39, 44, stn[6])
        c.vline(px0 + 7, 40, 44, stn[1])
        c.hline(px0 + 2, px0 + 6, 42, stn[1])  # carved lotus groove

    # Lower horizontal timber dado & protective base beam (x=11..52, y=38..42)
    c.rect(11, 38, 52, 42, dwd[0])
    c.hline(12, 51, 39, cha[5])
    c.hline(12, 51, 40, flw[2])
    c.hline(12, 51, 41, dwd[2])

    # --- Main Recessed Hardwood Bracket Wall & Vermilion Side Pillars (y=13..39) ---
    c.rect(6, 13, 57, 39, dwd[0])

    # Left & Right thick vermilion structural pillars (x=6..10 and x=53..57)
    for px0, is_left in ((6, True), (53, False)):
        for y in range(13, 39):
            c.px(px0, y, dwd[0])
            c.px(px0 + 1, y, brk[5] if is_left else red[3])
            c.px(px0 + 2, y, red[3] if is_left else red[2])
            c.px(px0 + 3, y, red[1])
            c.px(px0 + 4, y, dwd[0])
        for ry in (16, 36):
            c.hline(px0 + 1, px0 + 3, ry, org[4])
            c.px(px0 + 1, ry, org[5])

    # Inner recessed dark timber bracket board (x=11..52, y=14..38)
    for y in range(14, 38):
        for x in range(11, 53):
            if y == 14:
                col = dwd[0]  # deep eave shadow
            elif x == 11 or y == 15:
                col = dwd[1]
            else:
                plank = ((y - 15) // 4 + x // 18) % 2
                col = wod[2] if plank == 0 else dwd[3]
                if x < 24 and y < 26 and (x + y) % 5 == 0:
                    col = wod[3]
            c.px(x, y, col)

    # Decorative gold nail-studded inner frame border
    c.frame(11, 15, 52, 37, dwd[4])
    for sx in range(13, 52, 6):
        c.px(sx, 37, org[3])

    # --- 3/4 Blue-Grey Glazed Tile Canopy Roof (청기와 지붕, x=2..61, y=2..13) ---
    # Gilded upturned dragon-tail ridge finials (치미) at x=3..5 and x=58..60
    for fx, mirror in ((3, False), (58, True)):
        c.rect(fx, 1, fx + 2, 4, dwd[0])
        c.px(fx + (1 if not mirror else 1), 1, org[5])
        c.px(fx + (0 if not mirror else 2), 2, org[5])
        c.px(fx + 1, 2, org[4])
        c.px(fx + 1, 3, org[3])

    # Main 3/4 pitched glazed kawara roof plane (y=3..12)
    c.rect(5, 3, 58, 5, kaw[0])
    c.hline(6, 57, 3, ibu[6])  # top ridge highlight
    c.hline(6, 57, 4, ibu[4])
    for y in range(5, 13):
        overhang = (y - 5) // 2  # flares outward from x=4..59 down to x=2..61
        lx = max(2, 5 - overhang)
        rx = min(61, 58 + overhang)
        c.px(lx, y, kaw[0])
        c.px(rx, y, kaw[0])
        for x in range(lx + 1, rx):
            rib = (x % 4 == 0)
            valley = (x % 4 == 2)
            if y == 12:
                # Scalloped eave drip tiles (막새기와)
                col = ibu[5] if rib else (kaw[1] if valley else kaw[3])
            elif rib:
                col = kaw[6] if (x < 36 and y < 10) else kaw[5]
            elif valley:
                col = kaw[1] if y > 8 else kaw[2]
            else:
                col = kaw[4] if x < 34 else kaw[3]
            c.px(x, y, col)
    c.hline(2, 61, 13, kaw[0])
    for x in range(4, 60, 4):
        c.px(x, 13, org[4])  # gilded eave end-cap medallions

    # --- Central Imperial Header Plaque ("천하제일 / 영웅방", x=19..44, y=11..17) ---
    c.rect(19, 11, 44, 17, dwd[0])
    c.frame(20, 12, 43, 16, org[4])
    c.hline(20, 43, 12, org[5])
    c.rect(21, 13, 42, 15, red[2])
    # 4 crisp golden brush-calligraphy title characters
    for gx in (23, 28, 33, 38):
        c.hline(gx, gx + 2, 13, org[5])
        c.px(gx + 1, 14, org[5])
        c.px(gx, 15, org[4])
        c.px(gx + 2, 15, org[4])

    # --- Tournament Elimination Bracket Tree & Hanging Wooden Fighter Plaques ---
    # 1) Quarterfinal Row: 8 vertical wooden plaques along y=30..35
    qf_xs = [13, 18, 23, 28, 33, 38, 43, 48]
    # 2) Semifinal Row: 4 plaques along y=24..28
    sf_xs = [15, 25, 36, 46]
    # 3) Finalist Row: 2 plaques along y=19..23
    fn_xs = [20, 41]

    # Draw crimson & gold tournament bracket connector lines FIRST so plaques sit cleanly on top
    # QF pairs -> SF
    qf_pairs = [(14, 19, 16), (24, 29, 26), (34, 39, 37), (44, 49, 47)]
    for lx, rx, mx in qf_pairs:
        c.hline(lx, rx, 29, red[3])
        c.px(mx, 28, org[4])
    # Highlight winning advancing paths in bright gold
    c.hline(14, 16, 29, org[4])
    c.hline(26, 29, 29, org[4])
    c.hline(34, 37, 29, org[4])
    c.hline(47, 49, 29, org[4])

    # SF pairs -> Finalists
    c.hline(16, 26, 23, red[3])
    c.hline(16, 21, 23, org[4])
    c.hline(37, 47, 23, red[3])
    c.hline(42, 47, 23, org[4])

    # Finalists -> Champion crest slot (x=29..34, y=18..22)
    c.hline(21, 42, 19, org[4])

    # Draw 8 Quarterfinal Wooden Fighter Name Plaques (x..x+2, y=30..35)
    winners_qf = {0, 3, 4, 7}
    for idx, px0 in enumerate(qf_xs):
        c.rect(px0, 30, px0 + 2, 35, ced[5] if idx in winners_qf else ced[3])
        c.hline(px0, px0 + 2, 30, crm[6] if idx in winners_qf else ced[4])
        # Brush-written fighter name ink strokes
        c.px(px0 + 1, 31, ink[0])
        c.px(px0 + 1, 33, ink[1])
        if idx in winners_qf:
            c.px(px0 + 2, 34, red[3])  # red victory stamp

    # Draw 4 Semifinal Plaques (x..x+2, y=24..28)
    winners_sf = {0, 3}
    for idx, px0 in enumerate(sf_xs):
        c.rect(px0, 24, px0 + 2, 28, crm[5] if idx in winners_sf else ced[4])
        c.hline(px0, px0 + 2, 24, crm[6])
        c.px(px0 + 1, 25, ink[0])
        c.px(px0 + 1, 27, ink[0])
        if idx in winners_sf:
            c.px(px0 + 2, 27, red[3])

    # Draw 2 Finalist Gilded Plaques (x..x+3, y=19..22)
    for idx, px0 in enumerate(fn_xs):
        c.rect(px0, 19, px0 + 3, 22, org[3])
        c.rect(px0 + 1, 19, px0 + 2, 21, crm[6])
        c.px(px0 + 1, 20, ink[0])
        c.px(px0 + 2, 21, red[3])

    # Central Grand Champion Plaque ("장원/무림지존", x=29..34, y=18..23)
    c.rect(29, 18, 34, 23, org[4])
    c.hline(29, 34, 18, org[5])
    c.rect(30, 19, 33, 22, red[3])
    c.px(31, 20, org[5])
    c.px(32, 20, org[5])
    c.px(31, 21, crm[6])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-trn-seat — 64x48px (4x3, Class A)
# 무림맹 귀빈석 천막·태사 의자 3석 — Gold-fringed crimson viewing canopy shading
# three carved elder judges' chairs.
# ---------------------------------------------------------------------------
def make_trn_seat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]
    mapl = R["maple"]
    org = R["orange"]
    fol = R["foliage"]
    nav = R["navy"]

    # Ground contact shadow beneath raised VIP platform
    c.rect(3, 44, 60, 46, kur[0])
    c.hline(5, 58, 46, kur[1])

    # --- Raised VIP Carpeted Timber Platform (x=4..59, y=34..44) ---
    c.rect(4, 34, 59, 44, dwd[0])
    # 3/4 Top surface with crimson-burgundy brocade carpet & gold border (y=35..40)
    c.rect(5, 35, 58, 40, org[3])
    c.hline(5, 58, 35, org[4])
    c.rect(7, 36, 56, 39, mapl[2])
    c.hline(7, 56, 36, red[2])
    for gx in range(10, 55, 6):
        c.px(gx, 38, org[3])
    # Platform front timber molding (y=41..43)
    c.hline(5, 58, 41, cha[5])
    c.hline(5, 58, 42, flw[2])
    c.hline(5, 58, 43, dwd[2])
    for sx in range(9, 57, 8):
        c.px(sx, 42, org[4])

    # Back canopy posts (behind chairs, x=7..8 and x=55..56, y=16..35)
    for bx in (7, 55):
        c.rect(bx, 16, bx + 1, 35, dwd[1])
        c.vline(bx, 17, 34, red[1])

    # Dark shaded canopy interior backdrop top strip so chairs pop with rich 3D contrast
    c.rect(8, 16, 55, 22, mapl[0])

    # --- Three Carved Rosewood Elder Judges' Taishi Chairs (태사의자 3석) ---
    # Left Elder (cx=16), Central Alliance Chief (cx=32, taller gold crest), Right Elder (cx=47)
    chair_specs = [
        (11, 21, False),
        (26, 19, True),
        (42, 21, False),
    ]
    for cx0, y_top, is_chief in chair_specs:
        w = 12 if is_chief else 11
        cx1 = cx0 + w - 1
        mid = cx0 + w // 2

        # Winged horseshoe top-rail (태사의자 등받이 상단)
        c.rect(cx0, y_top + 1, cx1, y_top + 11, dwd[0])
        c.hline(cx0 - 1, cx1 + 1, y_top + 1, dwd[0])
        c.hline(cx0, cx1, y_top + 1, cha[6] if is_chief else cha[5])
        c.px(cx0 - 1, y_top + 2, org[4] if is_chief else cha[5])
        c.px(cx1 + 1, y_top + 2, org[3] if is_chief else cha[3])

        if is_chief:
            # Central Alliance Leader gold & jade crown crest on chair top
            c.rect(mid - 2, y_top - 1, mid + 2, y_top + 1, dwd[0])
            c.hline(mid - 1, mid + 1, y_top - 1, org[5])
            c.px(mid, y_top, fol[5])

        # Backrest side stiles & carved central splat panel
        c.rect(cx0 + 1, y_top + 2, cx1 - 1, y_top + 10, dwd[2])
        c.vline(cx0 + 1, y_top + 2, y_top + 10, cha[4])
        c.vline(cx1 - 1, y_top + 2, y_top + 10, wod[2])
        # Carved splat panel with inlaid jade/gold medallion
        c.rect(mid - 2, y_top + 2, mid + 2, y_top + 9, wod[3])
        c.frame(mid - 2, y_top + 2, mid + 2, y_top + 9, dwd[1])
        c.px(mid, y_top + 5, fol[5] if not is_chief else org[5])
        c.px(mid, y_top + 6, org[4])

        # 3/4 Seat cushion in crimson/gold silk (y = 31..34)
        sy = 31
        c.rect(cx0, sy, cx1, sy + 3, dwd[0])
        c.rect(cx0 + 1, sy, cx1 - 1, sy + 2, red[3] if not is_chief else org[4])
        c.hline(cx0 + 1, cx1 - 1, sy, red[4] if not is_chief else org[5])
        if is_chief:
            c.hline(cx0 + 2, cx1 - 2, sy + 1, red[3])

        # Projecting 3/4 Rosewood Armrests on left and right
        c.rect(cx0, sy - 3, cx0 + 1, sy + 1, dwd[0])
        c.px(cx0, sy - 3, cha[6])
        c.px(cx0 + 1, sy - 2, cha[5])
        c.rect(cx1 - 1, sy - 3, cx1, sy + 1, dwd[0])
        c.px(cx1 - 1, sy - 3, cha[5])
        c.px(cx1, sy - 2, cha[3])

        # Front chair legs + carved apron + low footrest stretcher (y = 34..39)
        c.rect(cx0, sy + 3, cx1, 39, None)  # carve clean space between legs first
        # Re-fill carpet behind chair under-space
        for yy in range(35, 40):
            for xx in range(cx0, cx1 + 1):
                c.px(xx, yy, red[2] if yy == 36 else mapl[2])
        # Seat front rail
        c.hline(cx0, cx1, 34, dwd[0])
        c.hline(cx0 + 1, cx1 - 1, 35, cha[4])
        # Left & right front legs
        c.rect(cx0, 34, cx0 + 1, 39, dwd[0])
        c.vline(cx0 + 1, 35, 38, cha[5])
        c.rect(cx1 - 1, 34, cx1, 39, dwd[0])
        c.vline(cx1 - 1, 35, 38, cha[3])
        # Low footrest stretcher bar
        c.hline(cx0 + 2, cx1 - 2, 38, cha[4])
        c.hline(cx0 + 2, cx1 - 2, 39, dwd[0])

    # --- Front Lacquered Canopy Corner Pillars + Tied-Back Silk Drapes (x=4..8, x=55..59) ---
    for px0, is_left in ((4, True), (56, False)):
        c.rect(px0, 15, px0 + 3, 41, dwd[0])
        c.vline(px0 + 1, 16, 40, brk[5] if is_left else red[3])
        c.vline(px0 + 2, 16, 40, red[2])
        c.hline(px0 + 1, px0 + 2, 40, org[4])

    # Swagged crimson silk side curtains cinched with gold cord & tassels
    # Left curtain tie-back (x=5..10, y=17..33)
    for y in range(17, 33):
        w_curt = 5 if y < 22 else (3 if y < 27 else 4)
        c.hline(5, 5 + w_curt, y, red[3] if y % 2 == 0 else red[2])
        c.px(5 + w_curt, y, dwd[0])
        c.px(6, y, red[4])
    c.hline(5, 8, 25, org[5])  # gold cinch tie
    c.vline(8, 26, 29, org[4])  # hanging tassel

    # Right curtain tie-back (x=53..58, y=17..33)
    for y in range(17, 33):
        w_curt = 5 if y < 22 else (3 if y < 27 else 4)
        c.hline(58 - w_curt, 58, y, red[2] if y % 2 == 0 else red[1])
        c.px(58 - w_curt, y, dwd[0])
        c.px(57, y, red[3])
    c.hline(55, 58, 25, org[4])
    c.vline(55, 26, 29, org[3])

    # --- 3/4 Gold-Fringed Crimson Viewing Pavilion Canopy Roof (y=1..18) ---
    # Gilded lotus finial crown at apex (x=29..34, y=1..4)
    c.rect(30, 1, 33, 4, dwd[0])
    c.hline(31, 32, 1, org[5])
    c.hline(30, 33, 2, org[5])
    c.hline(29, 34, 3, org[4])

    # Sloped 3/4 crimson silk tent roof (y=4..13) with golden rib seams
    for y in range(4, 14):
        t = (y - 4) / 9.0
        half_w = int(round(12 + t * 18))  # flares from width 24 at ridge to 60 at eaves
        lx = max(2, 32 - half_w)
        rx = min(61, 31 + half_w)
        c.px(lx, y, dwd[0])
        c.px(rx, y, dwd[0])

        left_rib = 32 - int(round(4 + t * 11))
        right_rib = 31 + int(round(4 + t * 11))
        for x in range(lx + 1, rx):
            if y == 4:
                col = org[5] if x < 34 else org[4]
            elif x in (left_rib, right_rib, 31):
                col = org[5] if x <= 31 else org[3]
            elif x < left_rib:
                # Bright sunlit top-left crimson silk slope
                col = brk[5] if (x + y) % 4 != 0 else red[4]
            elif x < 31:
                col = red[3] if y < 11 else red[4]
            elif x < right_rib:
                col = red[2]
            else:
                # Shaded right silk slope
                col = red[1] if (x + y) % 3 != 0 else mapl[2]
            c.px(x, y, col)

    # Gold eave trim cord (y=14)
    c.hline(2, 61, 14, org[4])
    c.hline(3, 32, 14, org[5])
    c.px(2, 14, dwd[0])
    c.px(61, 14, dwd[0])

    # Scalloped royal valance & bright dangling gold bullion fringe (y=15..18)
    for x in range(3, 61):
        tab = (x - 3) // 6
        in_tab = (x - 3) % 6
        is_notch = in_tab in (0, 5)
        val_col = red[3] if tab % 2 == 0 else nav[2]
        if x > 36:
            val_col = red[2] if tab % 2 == 0 else nav[1]
        c.px(x, 15, val_col)
        c.px(x, 16, org[4] if is_notch else val_col)
        if not is_notch:
            c.px(x, 17, org[5] if x < 34 else org[4])
            if in_tab in (2, 3):
                c.px(x, 18, org[3])

    # Hanging golden corner lantern/tassel drops at eave tips (x=3, x=60)
    for tx in (3, 60):
        c.vline(tx, 15, 19, org[5] if tx == 3 else org[4])
        c.px(tx, 20, red[3])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-trn-prize — 48x32px (3x2, Class A)
# 우승 상품 명검·황금패 전시대 — Crimson-draped prize plinth showcasing
# a glowing jade token and masterwork sword.
# ---------------------------------------------------------------------------
def make_trn_prize() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]
    mapl = R["maple"]
    org = R["orange"]
    fol = R["foliage"]
    tea = R["teal"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow beneath prize plinth
    c.ellipse(23.5, 28.5, 20.0, 2.5, kur[0])
    c.hline(6, 41, 30, kur[1])

    # --- 3/4 Carved Rosewood Plinth Draped in Crimson & Gold Brocade (x=5..42, y=13..29) ---
    # Left & right carved cabriole legs + lower stretcher (y=19..29)
    c.rect(5, 13, 42, 27, dwd[0])
    # Clear center under-arch slightly at y=27..29 so legs stand distinct
    c.rect(10, 26, 37, 29, None)
    c.ellipse(23.5, 28.5, 18.0, 1.8, kur[0])  # restore shadow under arch

    # Carved rosewood corner legs (x=5..9 and x=38..42, y=19..29)
    for lx0, is_left in ((5, True), (38, False)):
        c.rect(lx0, 19, lx0 + 4, 29, dwd[0])
        c.vline(lx0 + 1, 20, 27, cha[5] if is_left else cha[4])
        c.vline(lx0 + 2, 20, 27, wod[3] if is_left else wod[2])
        c.vline(lx0 + 3, 20, 27, dwd[2])
        # Gilded claw foot
        c.hline(lx0 + 1, lx0 + 3, 28, org[4] if is_left else org[3])

    # 3/4 Crimson velvet tabletop plane (x=6..41, y=13..19)
    c.rect(6, 13, 41, 19, org[4])
    c.hline(6, 41, 13, org[5])
    c.vline(6, 13, 19, org[5])
    c.rect(7, 14, 40, 18, red[3])
    c.hline(7, 34, 14, brk[5])  # top-left velvet highlight
    c.hline(8, 39, 18, red[2])

    # Ceremonial front crimson & gold brocade apron hanging down center (x=11..36, y=19..27)
    c.rect(10, 19, 37, 26, dwd[0])
    c.rect(11, 19, 36, 25, red[2])
    c.vline(11, 19, 25, org[4])
    c.vline(36, 19, 25, org[3])
    c.hline(11, 36, 25, org[4])
    # Gold bullion fringe along bottom of ceremonial apron (y=26..27)
    for fx in range(12, 36, 2):
        c.px(fx, 26, org[5] if fx < 25 else org[4])
        c.px(fx, 27, org[3])
    # Embroidered golden martial emblem on front apron (cx=23..24, y=21..23)
    c.rect(21, 21, 26, 23, mapl[1])
    c.frame(21, 21, 26, 23, org[4])
    c.px(23, 22, org[5])
    c.px(24, 22, org[5])

    # --- Prize 1: Glowing Jade & Gold Champion Token Plaque (황금패·옥패, x=19..31, y=1..14) ---
    # Carved golden lotus stand on back-center of tabletop
    c.rect(20, 11, 30, 14, dwd[0])
    c.hline(21, 29, 12, org[4])
    c.hline(21, 29, 13, org[3])

    # Upright ornate gold champion plaque ("황금패") with radiant glowing jade core
    c.rect(20, 2, 30, 11, dwd[0])
    c.px(20, 2, None)
    c.px(30, 2, None)
    c.hline(22, 28, 1, dwd[0])
    # Radiant sculpted gold bezel
    c.rect(21, 2, 29, 10, org[4])
    c.hline(22, 28, 2, org[5])
    c.vline(21, 3, 9, org[5])
    c.vline(29, 3, 9, org[3])
    # Luminous emerald-jade champion medallion inset (x=23..27, y=4..9)
    c.rect(23, 4, 27, 9, fol[3])
    c.rect(23, 4, 26, 8, fol[5])
    c.rect(24, 5, 26, 7, tea[5])
    c.px(24, 5, wht[6])  # bright inner jade glow core
    c.px(25, 5, fol[6])
    c.px(24, 6, fol[6])
    # Subtle green jade bounce-glow pixels on surrounding tabletop & gold bezel
    c.px(22, 6, fol[5])
    c.px(28, 6, fol[4])
    c.px(24, 14, tea[4])
    c.px(25, 14, fol[4])

    # --- Prize 2: Masterwork Wuxia Sword on Twin cradles (명검, x=6..42, y=11..18) ---
    # Two miniature darkwood sword cradles at x=15..16 and x=34..35
    for sx in (15, 34):
        c.rect(sx, 14, sx + 1, 17, dwd[0])
        c.px(sx, 15, cha[5])

    # Lacquered ebony & gold scabbard resting slightly behind blade (x=14..39, y=13..14)
    c.hline(14, 39, 13, kur[1])
    c.hline(14, 38, 14, kur[2])
    for gx in (15, 26, 37):
        c.px(gx, 13, org[5])
        c.px(gx, 14, org[3])

    # Forged Masterwork Sword displayed prominently in foreground (x=7..41, y=15..17)
    # 1) Ornate gilded dragon pommel & silk-wrapped hilt (x=7..13)
    c.rect(7, 15, 8, 17, dwd[0])
    c.px(7, 16, org[5])
    c.px(8, 16, org[4])
    # Trailing crimson silk sword tassel hanging off pommel (x=5..7, y=17..22)
    c.px(6, 17, red[4])
    c.px(5, 18, red[4])
    c.px(5, 19, red[3])
    c.px(6, 19, red[2])
    c.px(5, 20, org[5])
    # Braided darkwood & gold hilt grip (x=9..12)
    for hx in range(9, 13):
        c.px(hx, 15, dwd[0])
        c.px(hx, 16, org[4] if hx % 2 == 1 else mapl[2])
        c.px(hx, 17, dwd[0])
    # Sculpted golden dragon-wing crossguard (x=13..14, y=14..18)
    c.vline(13, 14, 18, org[5])
    c.vline(14, 14, 18, org[3])
    c.px(13, 13, dwd[0])
    c.px(13, 19, dwd[0])

    # 2) Gleaming cold-forged silver-azure steel blade (x=15..41, y=15..17)
    for bx in range(15, 40):
        c.px(bx, 15, cwh[5] if bx % 6 != 0 else wht[6])  # razor upper bevel glint
        c.px(bx, 16, gls[4] if 18 <= bx <= 35 else stl[5])  # tempered blue-steel fuller groove
        c.px(bx, 17, stl[3])
    # Razor sword point at right (x=40..41)
    c.px(40, 15, wht[6])
    c.px(40, 16, stl[5])
    c.px(41, 16, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-trn-drum — 48x48px (3x3, Class A)
# 비무대회 대형 쌍북 연주대 — Twin ornate war drums mounted on dragon-carved
# stands to signal bouts.
# ---------------------------------------------------------------------------
def make_trn_drum() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]

    # Ground contact shadow under twin dragon drum frames and central mallet rack
    c.ellipse(12.5, 43.5, 10.5, 2.8, kur[0])
    c.ellipse(35.5, 43.5, 10.5, 2.8, kur[0])
    c.rect(10, 42, 37, 45, kur[0])
    c.hline(6, 41, 45, kur[1])

    def draw_single_war_drum(cx_mid: int, is_left_drum: bool) -> None:
        lx = cx_mid - 10
        rx = cx_mid + 10

        # --- 3/4 Carved Dragon-Leg Timber Stand Base (y=29..44) ---
        # Front & back sleeper feet on left and right of stand
        for fx in (lx + 1, rx - 3):
            c.rect(fx, 38, fx + 2, 44, dwd[0])
            c.vline(fx + 1, 39, 43, cha[5] if fx < cx_mid else cha[3])
            c.px(fx + 1, 38, org[4])
        # Horizontal lower tie beam with gold cloud scroll (y=39..41)
        c.rect(lx + 3, 39, rx - 3, 41, dwd[0])
        c.hline(lx + 4, rx - 4, 40, red[2] if not is_left_drum else red[3])
        c.px(cx_mid, 40, org[5])
        c.px(cx_mid - 1, 40, org[4])

        # Side vertical dragon-post uprights cradling the drum (y=15..39)
        for px0, side_l in ((lx + 1, True), (rx - 2, False)):
            c.rect(px0, 15, px0 + 1, 39, dwd[0])
            c.vline(px0 + (1 if side_l else 0), 16, 38, red[3] if side_l else red[1])
            # Sculpted golden dragon-head finial at top of side upright (y=12..16)
            c.rect(px0 - 1, 12, px0 + 2, 15, dwd[0])
            c.px(px0, 12, org[5])
            c.px(px0 + 1, 13, org[4])
            c.px(px0, 14, org[4])
            c.px(px0 + (1 if side_l else 0), 15, org[3])  # brass suspension ring

        # --- 3/4 Vermilion Lacquered Barrel Body extending up-back (y=6..24) ---
        # Upper barrel cylinder crown visible above tilted front rawhide head
        for y in range(6, 24):
            for x in range(lx + 2, rx - 1):
                dx = (x - cx_mid) / 8.8
                dy_top = (y - 13.0) / 6.8
                if dx * dx + dy_top * dy_top <= 1.08:
                    if dx * dx + dy_top * dy_top >= 0.86 or y == 6:
                        c.px(x, y, dwd[0])
                    else:
                        # Glossy vermilion barrel staves shaded left-to-right
                        if abs(y - 9) == 0:
                            col = org[5] if dx < 0 else org[3]  # golden barrel hoop
                        elif dx < -0.35:
                            col = red[3]
                        elif dx < 0.05:
                            col = brk[5]  # specular lacquer highlight band
                        elif dx < 0.45:
                            col = red[2]
                        else:
                            col = red[1]
                        if int(round(dx * 8)) % 3 == 0 and abs(y - 9) != 0:
                            col = red[2] if dx < 0 else red[0]  # stave seam
                        c.px(x, y, col)

        # --- Tilted 3/4 Circular Rawhide Drumhead Facing Forward-Up (cy=22.5, rx=8.5, ry=8.0) ---
        cy_h = 22.5
        rx_h, ry_h = 8.4, 7.8
        for y in range(13, 32):
            for x in range(lx + 1, rx):
                dx = (x - cx_mid) / rx_h
                dy = (y - cy_h) / ry_h
                r2 = dx * dx + dy * dy
                if r2 <= 1.05:
                    r = math.sqrt(r2)
                    ang = math.atan2(dy, dx)
                    if r >= 0.90:
                        c.px(x, y, dwd[0])
                    elif r >= 0.77:
                        # Vermilion rim & ring of gleaming brass tack rivets
                        spoke = int(round((ang + math.pi) / (2 * math.pi) * 12))
                        ang_spoke = -math.pi + spoke * (2 * math.pi / 12)
                        if abs(ang - ang_spoke) < 0.14:
                            c.px(x, y, org[5] if (dx + dy) < 0 else org[3])
                        else:
                            c.px(x, y, red[3] if (dx + dy) < 0 else red[1])
                    else:
                        # Stretched parchment rawhide drumskin + crimson martial dragon/taiji swirl
                        if r <= 0.44:
                            # Swirling crimson & gold martial taiji/flame emblem
                            swirl = dx * 0.7 + dy * 0.7 + 0.35 * math.sin(dy * 5.0)
                            if r < 0.15:
                                col = org[5]
                            elif swirl > 0.02:
                                col = red[3] if dx < 0 else red[2]
                            else:
                                col = dwd[1] if dy > 0 else red[1]
                        elif 0.44 < r <= 0.52:
                            col = org[4] if (dx + dy) < 0 else org[3]
                        else:
                            light = -dx * 0.6 - dy * 0.6
                            if light > 0.25:
                                col = crm[6]
                            elif light > -0.15:
                                col = crm[5] if (x + y) % 5 != 0 else cha[7]
                            else:
                                col = kin[3]
                        c.px(x, y, col)

    # Render Twin War Drums (Left cx=12, Right cx=35)
    draw_single_war_drum(12, True)
    draw_single_war_drum(35, False)

    # --- Central Carved Dragon Bridge & Crossed Drum Mallets Rack (x=20..27, y=18..43) ---
    # Golden cloud-dragon bridge linking the two drum stands at y=20..24
    c.rect(21, 20, 26, 24, dwd[0])
    c.hline(22, 25, 21, org[5])
    c.hline(22, 25, 22, red[3])
    c.hline(22, 25, 23, org[3])

    # Central pedestal mallet holder & crossed padded war-drum beaters (북채, y=28..43)
    c.rect(21, 35, 26, 43, dwd[0])
    c.rect(22, 36, 25, 42, wod[2])
    c.hline(22, 25, 36, cha[5])
    # Two angled hardwood drumstick shafts emerging upward from holder (y=26..37)
    c.line(23, 37, 20, 28, cha[6])
    c.line(24, 37, 27, 28, cha[5])
    # Padded white deerskin striker balls with crimson neck wraps at top of beaters
    for bx, by in ((20, 27), (27, 27)):
        c.rect(bx - 1, by - 1, bx + 1, by + 1, kur[1])
        c.px(bx, by - 1, wht[6])
        c.px(bx - 1, by, wht[6])
        c.px(bx, by, crm[5])
        c.px(bx, by + 1, red[3])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-trn-flag — 48x48px (3x3, Class A)
# 오대세가·구파일방 형형색색 깃발 3열 — Trio of colorful embroidered sect banners
# planted in heavy stone socket bases.
# ---------------------------------------------------------------------------
def make_trn_flag() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    cha = R["cha"]
    stn = R["stone"]
    flg = R["flagstone"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    blu = R["blue"]
    nav = R["navy"]
    fol = R["foliage"]
    grn = R["green"]
    tea = R["teal"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    stl = R["steel"]

    # Ground contact shadow beneath three stone flag socket bases
    c.ellipse(9.5, 44.0, 6.5, 2.2, kur[0])
    c.ellipse(23.5, 43.0, 7.0, 2.4, kur[0])
    c.ellipse(38.5, 44.0, 6.5, 2.2, kur[0])

    # Specs for the 3 Sect Banners: (pole_x, base_y, theme)
    # Left: Azure/Indigo Wudang/Huashan | Center: Vermilion/Gold Alliance/Shaolin | Right: Jade-Emerald Beggar/Emei
    specs = [
        (7, 44, "azure"),
        (21, 43, "crimson"),
        (35, 44, "jade"),
    ]

    for px_pole, by_bot, theme in specs:
        # --- 1) Heavy Chiseled Granite Socket Base (석재 깃대 받침, w=9, h=8) ---
        bx0 = px_pole - 3
        bx1 = px_pole + 5
        by0 = by_bot - 7
        c.rect(bx0, by0 + 1, bx1, by_bot, kur[0])
        c.px(bx0, by0 + 1, None)
        c.px(bx1, by0 + 1, None)
        # 3/4 Top stone collar bevel
        c.hline(bx0 + 1, bx1 - 1, by0 + 1, stn[6])
        c.hline(bx0 + 1, bx1 - 1, by0 + 2, stn[5])
        # Chiseled vertical granite drum face
        c.rect(bx0 + 1, by0 + 3, bx1 - 1, by_bot - 1, stn[3])
        c.vline(bx0 + 1, by0 + 2, by_bot - 1, stn[5])
        c.vline(bx0 + 2, by0 + 3, by_bot - 1, stn[4])
        c.vline(bx1 - 1, by0 + 3, by_bot - 1, flg[1])
        c.hline(bx0 + 2, bx1 - 2, by_bot - 2, flg[2])
        # Brass socket collar clamping flagpole
        c.rect(px_pole - 1, by0, px_pole + 2, by0 + 2, kur[0])
        c.hline(px_pole, px_pole + 1, by0 + 1, org[4])

        # --- 2) Tall Lacquered Pole & Gilded Spear Finial ---
        top_y = 1 if theme == "crimson" else 3
        c.rect(px_pole, top_y + 4, px_pole + 1, by0 + 1, dwd[0])
        c.vline(px_pole, top_y + 5, by0, cha[5])  # sunlit pole shaft
        # Spearhead finial + red horsehair tuft at top
        c.vline(px_pole, top_y, top_y + 2, stl[6])
        c.px(px_pole + 1, top_y + 1, stl[4])
        c.hline(px_pole - 1, px_pole + 2, top_y + 3, org[5])
        c.px(px_pole - 1, top_y + 4, red[3])
        c.px(px_pole + 2, top_y + 4, red[2])

        # Horizontal top crossbar arm holding vertical banner (extends right of pole)
        arm_y = top_y + 5
        c.hline(px_pole - 1, px_pole + 10, arm_y, dwd[0])
        c.hline(px_pole, px_pole + 9, arm_y + 1, org[4])
        c.px(px_pole + 10, arm_y + 1, org[5])

        # --- 3) Fluttering Embroidered Vertical Sect Banner Cloth ---
        ban_top = arm_y + 2
        ban_bot = by0 - 3
        if theme == "azure":
            c_dark, c_mid, c_hi, c_trim, c_emb = nav[1], blu[2], blu[4], cwh[5], wht[6]
        elif theme == "crimson":
            c_dark, c_mid, c_hi, c_trim, c_emb = red[0], red[2], brk[5], org[4], org[5]
        else:
            c_dark, c_mid, c_hi, c_trim, c_emb = fol[1], fol[3], grn[4], org[4], crm[6]

        for y in range(ban_top, ban_bot + 1):
            # Gentle wind wave ripple offset (0 or +1 px)
            wave = 1 if ((y - ban_top) // 5) % 2 == 1 else 0
            lx_b = px_pole + 2
            rx_b = px_pole + 9 + wave

            # Swallowtail bottom cutout on last 4 rows
            rel_bot = ban_bot - y
            mid_b = px_pole + 5 + wave
            for x in range(lx_b, rx_b + 1):
                if rel_bot < 4 and abs(x - mid_b) <= (3 - rel_bot):
                    continue
                is_edge = (x == lx_b or x == rx_b or y == ban_top or rel_bot == 0)
                is_flame_tooth = (x == rx_b and (y % 3 == 0))
                if is_flame_tooth:
                    c.px(x + 1, y, c_trim)  # serrated martial banner streamer tooth
                if is_edge:
                    col = c_trim if (x < rx_b or y < ban_top + 14) else org[3]
                else:
                    fold = (x - lx_b + (y - ban_top) // 4) % 4
                    if fold == 0:
                        col = c_hi
                    elif fold in (1, 2):
                        col = c_mid
                    else:
                        col = c_dark
                c.px(x, y, col)

            # Tie loops binding banner left edge to pole
            if (y - ban_top) % 4 == 1 and y < ban_bot - 2:
                c.px(px_pole + 1, y, c_trim)

        # Embroidered Sect Crest & Calligraphy Characters in the center of each banner
        cy_crest = ban_top + 6
        cx_crest = px_pole + 5
        if theme == "azure":
            # Wudang/Huashan Taiji & Sword motif in crisp silver-white & gold
            c.frame(cx_crest - 1, cy_crest - 2, cx_crest + 2, cy_crest + 1, c_emb)
            c.px(cx_crest, cy_crest - 1, org[5])
            c.px(cx_crest + 1, cy_crest, nav[1])
            c.vline(cx_crest, cy_crest + 3, cy_crest + 8, c_emb)
            c.hline(cx_crest - 1, cx_crest + 1, cy_crest + 4, org[4])
        elif theme == "crimson":
            # Grand Alliance / Shaolin golden character crest + lotus flame
            c.hline(cx_crest - 1, cx_crest + 2, cy_crest - 2, org[5])
            c.vline(cx_crest, cy_crest - 2, cy_crest + 2, org[5])
            c.vline(cx_crest + 1, cy_crest - 1, cy_crest + 2, org[4])
            c.hline(cx_crest - 1, cx_crest + 2, cy_crest, org[5])
            c.hline(cx_crest - 1, cx_crest + 2, cy_crest + 2, org[4])
            # Second character below
            c.frame(cx_crest - 1, cy_crest + 5, cx_crest + 2, cy_crest + 8, org[5])
            c.px(cx_crest, cy_crest + 6, wht[6])
        else:
            # Jade Sect Bamboo-Dragon / Lotus crest
            c.px(cx_crest + 1, cy_crest - 2, org[5])
            c.hline(cx_crest, cx_crest + 2, cy_crest - 1, c_emb)
            c.hline(cx_crest - 1, cx_crest + 2, cy_crest, tea[5])
            c.px(cx_crest + 1, cy_crest + 1, org[5])
            c.vline(cx_crest + 1, cy_crest + 3, cy_crest + 8, c_emb)
            c.px(cx_crest, cy_crest + 5, tea[5])
            c.px(cx_crest + 2, cy_crest + 7, tea[5])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-trn-reg — 48x32px (3x2, Class A)
# 참가자 명부·신분패 접수 천막 탁자 — Registration table stacked with wooden
# competitor badges, ink brushes, and scroll.
# ---------------------------------------------------------------------------
def make_trn_reg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    red = R["red"]
    org = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    crm = R["cream"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Ground contact shadow beneath four table legs
    c.ellipse(23.5, 28.5, 21.0, 2.3, kur[0])
    c.hline(5, 42, 30, kur[1])

    # --- Back/Inner Table Legs peeking beneath apron (x=9..11, x=36..38, y=21..27) ---
    for bx in (9, 36):
        c.rect(bx, 21, bx + 2, 27, dwd[0])
        c.vline(bx + 1, 22, 26, dwd[3])

    # --- Front Table Legs & Stretcher Rails (x=4..7 and x=40..43, y=19..29) ---
    for lx in (4, 40):
        c.rect(lx, 19, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 20, 28, cha[5] if lx < 20 else cha[4])
        c.vline(lx + 2, 20, 28, flw[2])
        # Side stretcher bar connecting front & back leg
        if lx == 4:
            c.hline(7, 9, 25, dwd[1])
        else:
            c.hline(38, 40, 25, dwd[1])

    # Front hardwood table apron (x=4..43, y=18..21)
    c.rect(4, 18, 43, 21, dwd[0])
    c.hline(5, 42, 19, flw[3])
    c.hline(5, 42, 20, wod[2])

    # --- 3/4 Rectangular Hardwood Tabletop (x=3..44, y=8..18) ---
    c.rect(3, 8, 44, 18, dwd[0])
    for y in range(9, 18):
        seam = (y in (12, 15))
        for x in range(4, 44):
            if seam:
                col = flw[2]
            else:
                bias = (44 - x) + (18 - y) * 2
                if bias > 38:
                    col = cha[7] if (x + y) % 6 != 0 else ced[5]
                elif bias > 20:
                    col = cha[6] if (x + y) % 5 != 0 else flw[4]
                else:
                    col = cha[5]
            c.px(x, y, col)
    # Sunlit top-left tabletop rim bevel
    c.hline(4, 40, 9, ced[6])
    c.vline(4, 9, 17, ced[5])

    # --- Indigo/Navy Tournament Registration Cloth Runner Draped Front-Left (x=7..24, y=8..26) ---
    c.rect(7, 8, 24, 18, nav[1])
    c.vline(7, 8, 18, org[4])
    c.vline(24, 8, 18, org[3])
    c.rect(8, 9, 23, 17, blu[2])
    c.hline(8, 23, 9, blu[3])
    # Front hanging runner banner flap (x=7..24, y=18..26)
    c.rect(7, 18, 24, 26, dwd[0])
    c.rect(8, 19, 23, 25, nav[2])
    c.vline(8, 19, 25, org[4])
    c.vline(23, 19, 25, org[3])
    c.hline(8, 23, 25, org[4])
    # White/gold registration emblem patch ("명부") on front cloth flap
    c.rect(13, 20, 18, 24, crm[5])
    c.px(14, 21, ink[0])
    c.px(16, 21, ink[0])
    c.px(15, 22, ink[1])
    c.px(17, 23, red[3])

    # --- Prop 1: Unrolled Xuan-Paper Competitor Roster Scroll (x=9..23, y=10..16) ---
    # Left & right crimson scroll wooden rollers
    for rx_s in (9, 22):
        c.rect(rx_s, 10, rx_s + 1, 16, dwd[0])
        c.px(rx_s, 10, org[5])
        c.px(rx_s, 16, org[4])
        c.vline(rx_s, 11, 15, red[3])
    # Creamy xuan paper sheet with vertical ink fighter names & red registration seals
    c.rect(11, 11, 21, 15, crm[6])
    c.hline(11, 21, 15, crm[4])
    for cx_col in (13, 16, 19):
        c.px(cx_col, 12, ink[0])
        c.px(cx_col, 13, ink[1])
        c.px(cx_col, 14, red[3] if cx_col != 16 else ink[0])

    # --- Prop 2: Upright Wooden Brush Stand, Inkstone & Cinnabar Seal Pot (x=26..33, y=3..16) ---
    # Dark slate inkstone (벼루, x=26..30, y=13..16)
    c.rect(26, 13, 30, 16, kur[0])
    c.rect(27, 14, 29, 15, ink[0])  # glossy wet black ink pool
    c.px(27, 14, cwh[4])  # wet ink highlight glint
    # Small vermilion cinnabar seal-paste jar (인주함, x=31..33, y=14..16)
    c.rect(31, 14, 33, 16, dwd[0])
    c.px(32, 14, red[4])
    c.px(32, 15, red[3])

    # Miniature carved upright brush rack behind inkstone (필가, x=26..32, y=3..12)
    c.vline(26, 4, 12, dwd[0])
    c.vline(32, 4, 12, dwd[0])
    c.hline(25, 33, 4, dwd[0])
    c.hline(26, 32, 3, cha[6])  # top crossbar highlight
    # Two hanging bamboo calligraphy brushes (x=28, x=30)
    for bx in (28, 30):
        c.vline(bx, 5, 8, cha[6])
        c.px(bx, 9, wht[6])
        c.px(bx, 10, ink[0])  # ink-dipped brush tip

    # --- Prop 3: Neat Stacks of Wooden Competitor ID Badges with Red Tassels (신분패, x=34..42, y=7..17) ---
    # Back stack (x=35..39, y=7..12)
    c.rect(35, 7, 39, 12, dwd[0])
    c.rect(36, 8, 38, 10, ced[5])
    c.hline(36, 38, 8, crm[6])
    c.px(37, 9, ink[1])
    c.hline(36, 38, 11, cha[4])  # stacked badge side layers

    # Front stack (x=36..41, y=11..16) with dangling crimson tassel cords over front right edge
    c.rect(36, 11, 41, 16, dwd[0])
    c.rect(37, 12, 40, 14, cha[7])
    c.hline(37, 40, 12, crm[6])
    c.px(38, 13, red[3])  # red number stamp on top badge
    c.px(39, 13, ink[0])
    c.hline(37, 40, 15, cha[4])
    # Crimson silk neck/waist cords trailing over right table edge
    c.px(41, 14, red[4])
    c.px(42, 15, red[3])
    c.px(42, 16, red[4])
    c.px(42, 17, org[4])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-trn-inc — 32x48px (2x3, Class A)
# 시간 측정용 대형 청동 선향 타이머 — Ornate bronze incense-stick timekeeper
# stand measuring tournament round duration.
# ---------------------------------------------------------------------------
def make_trn_inc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    stn = R["stone"]
    mid = R["midori"]
    mos = R["moss"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    kin = R["kinari"]
    wht = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]

    # Ground contact shadow beneath octagonal granite & bronze pedestal
    c.ellipse(15.5, 44.0, 11.5, 2.6, kur[0])
    c.hline(7, 24, 46, kur[1])

    # --- Lower Carved Granite Plinth (x=5..26, y=41..45) ---
    c.rect(5, 41, 26, 45, kur[0])
    c.px(5, 41, None)
    c.px(26, 41, None)
    c.hline(6, 25, 41, stn[6])
    c.hline(6, 25, 42, stn[4])
    c.hline(6, 25, 43, stn[3])
    c.hline(6, 25, 44, stn[1])
    c.vline(6, 41, 44, stn[5])

    # --- Four Cast-Bronze Beast Legs & 3/4 Ash-Catching Basin (향로 반, y=30..41) ---
    # Left & right cast-bronze claw legs (x=7..9 and x=22..24, y=36..41)
    for lx, is_l in ((7, True), (22, False)):
        c.rect(lx, 36, lx + 2, 41, kur[0])
        c.vline(lx + 1, 37, 40, mid[5] if is_l else mid[3])
        c.px(lx + 1, 40, org[4])

    # Central bronze chime resonator disc under basin (x=12..19, y=38..40)
    c.rect(12, 38, 19, 40, kur[0])
    c.hline(13, 18, 39, org[4])
    c.px(14, 39, org[5])

    # 3/4 Elliptical Bronze Ash Basin & Pale Grey Incense Ash Bed (cx=15.5, y=30..37)
    c.rect(6, 31, 25, 37, kur[0])
    c.px(6, 31, None)
    c.px(25, 31, None)
    c.px(6, 37, None)
    c.px(25, 37, None)
    # Bronze basin front belly (y=34..36) with antique verdigris patina & gold rim
    for x in range(7, 25):
        c.px(x, 34, org[4] if x < 18 else org[3])  # gilded lip ring
        c.px(x, 35, mid[5] if x < 14 else (mid[4] if x < 20 else mid[2]))
        c.px(x, 36, mid[3] if x < 16 else mid[1])
    # Top 3/4 ash bed plane (x=7..24, y=31..33)
    c.hline(8, 23, 31, mid[5])
    for y in range(32, 34):
        for x in range(8, 24):
            c.px(x, y, kin[4] if (x + y) % 3 != 0 else kin[3])
    # Sounding brass gong-plate resting on right side of basin beneath hanging bell weight!
    c.rect(19, 32, 22, 33, org[5])
    c.px(22, 33, org[3])

    # --- Twin Dragon-Carved Bronze Timekeeper Side Columns (x=7..9, x=22..24, y=10..32) ---
    for px0, is_l in ((7, True), (22, False)):
        c.rect(px0, 10, px0 + 2, 32, kur[0])
        for y in range(11, 32):
            if y in (15, 21, 27):
                # Brass time-scale graduation collars
                c.px(px0 + 1, y, org[5] if is_l else org[4])
            else:
                c.px(px0 + 1, y, mid[5] if (is_l and y % 2 == 0) else (mos[4] if is_l else mid[3]))
        # Coiling bronze dragon ear loops on outer edges
        for ey in (14, 22):
            ox = px0 - 1 if is_l else px0 + 3
            c.px(ox, ey, mid[4] if is_l else mid[2])
            c.px(ox, ey + 1, kur[0])

    # Horizontal fine bronze time-marker crossbar wire behind incense stick at mid-round (y=21)
    c.hline(10, 21, 21, mid[2])

    # --- Ornate Arched Bronze Pavilion Crown at Top (x=5..26, y=5..11) ---
    c.rect(5, 7, 26, 10, kur[0])
    c.rect(8, 5, 23, 7, kur[0])
    c.hline(13, 18, 4, kur[0])
    # Gilded ridge & antique patinated bronze arch beam
    c.hline(14, 17, 4, org[5])
    c.hline(9, 22, 6, mid[5])
    c.hline(9, 16, 5, mid[6])
    c.hline(6, 25, 8, org[4])
    c.hline(6, 17, 8, org[5])
    c.hline(6, 25, 9, mid[3])
    # Upturned bronze eave horns
    c.px(4, 7, org[5])
    c.px(4, 8, kur[0])
    c.px(27, 7, org[4])
    c.px(27, 8, kur[0])

    # --- Central Graduated Giant Sandalwood Incense Stick (대형 선향, x=15..16, y=13..33) ---
    # Bronze lotus clamp socket in center of ash bed (y=30..33)
    c.rect(14, 30, 17, 33, kur[0])
    c.hline(14, 17, 31, org[5])
    c.hline(15, 16, 32, mid[4])

    # Upright thick aromatic incense stick (y=15..30)
    for y in range(15, 31):
        if y in (19, 23, 27):
            # Gold leaf quarter-hour graduation marks
            c.px(15, y, org[5])
            c.px(16, y, org[3])
        else:
            c.px(15, y, aka[5])
            c.px(16, y, cha[3])

    # Red silk trip-thread draped across burning stick to a suspended golden bell-weight (x=17..21)
    # When the ember burns down to y=19, the thread severs and drops the golden bell onto the chime plate!
    c.hline(16, 20, 19, red[3])
    c.vline(20, 19, 24, red[3])
    # Suspended miniature golden dragon-bell weight (x=19..21, y=25..28)
    c.rect(19, 25, 21, 28, dwd[0])
    c.px(20, 25, org[5])
    c.px(19, 26, org[5])
    c.px(20, 26, org[4])
    c.px(20, 27, org[5])

    # Glowing Burning Ember Tip at top of incense stick (y=13..14)
    c.px(15, 14, red[3])
    c.px(16, 14, red[2])
    c.px(15, 13, org[5])
    c.px(16, 13, red[4])
    c.px(15, 12, wht[6])  # white-hot glowing ember tip

    # Delicate stylized opaque pixel-art wisp of pale blue-white incense smoke curling up (y=1..11)
    smoke_pts = [
        (16, 11, cwh[4]),
        (16, 10, cwh[5]),
        (15, 3, cwh[4]),
        (14, 2, til[6]),
        (15, 1, til[5]),
    ]
    for sx, sy, scol in smoke_pts:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-trn-bnch — 64x32px (4x2, Class A)
# 관중용 2단 계단식 나무 관람 벤치 — Two-tier rustic timber spectator bleachers
# for martial tournament crowds.
# ---------------------------------------------------------------------------
def make_trn_bnch() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    org = R["orange"]
    red = R["red"]

    # Ground contact shadow across full 4-tile bleacher span
    c.rect(2, 28, 61, 30, kur[0])
    c.hline(4, 59, 30, kur[1])
    c.px(2, 30, None)
    c.px(61, 30, None)

    trestle_xs = [6, 22, 39, 54]

    # --- Under-bleacher Longitudinal Cross-Braces & Back Trestle Legs (y=12..28) ---
    # Deep shadow cavity under upper & lower benches
    c.rect(5, 13, 58, 26, dwd[0])
    # Horizontal timber tie-rail running between trestles underneath (y=24..25)
    c.hline(6, 57, 24, dwd[3])
    c.hline(6, 57, 25, dwd[1])
    # Back vertical support posts under upper tier peeking down at y=22..27
    for tx in trestle_xs:
        c.rect(tx + 1, 22, tx + 3, 28, dwd[0])
        c.vline(tx + 2, 23, 27, wod[2])

    # Clear open air between trestle legs along bottom y=26..27 so individual legs read crisp!
    for x in range(2, 62):
        in_leg = any(tx <= x <= tx + 4 for tx in trestle_xs)
        if not in_leg:
            c.px(x, 26, None)
            c.px(x, 27, None)

    # --- Tier 2 (Upper / Back) Spectator Bench Seat (x=3..60, y=4..14) ---
    c.rect(3, 4, 60, 14, dwd[0])
    # 3/4 Top seat planks of Upper Tier (2 seasoned planks: y=5..7 and y=8..10)
    for y in range(5, 11):
        is_seam = (y == 7)
        for x in range(4, 60):
            if is_seam:
                col = dwd[2]
            else:
                joint = ((x + (0 if y < 7 else 19)) % 28 == 0 and 6 < x < 57)
                if joint:
                    col = flw[2]
                else:
                    bias = (60 - x) + (11 - y) * 3
                    if y == 5 and x < 48:
                        col = ced[6]  # crisp sunlit top-back bevel
                    elif bias > 42:
                        col = ced[5] if (x + y) % 5 != 0 else cha[7]
                    elif bias > 22:
                        col = cha[6] if (x * 2 + y) % 7 != 0 else flw[4]
                    else:
                        col = flw[4]
            c.px(x, y, col)
    c.vline(4, 5, 10, ced[6])

    # Iron carriage bolts / wooden dowel pegs over the 4 trestles on upper seat
    for tx in trestle_xs:
        c.px(tx + 2, 6, kur[2])
        c.px(tx + 2, 9, kur[2])

    # Upper Tier Front Vertical Fascia Apron (y=11..13)
    c.hline(4, 59, 11, flw[3])
    c.hline(4, 59, 12, flw[2])
    c.hline(4, 59, 13, dwd[1])

    # Stepped diagonal/notched stringer knees connecting Upper Tier down to Lower Tier (y=12..16)
    for tx in trestle_xs:
        c.rect(tx, 12, tx + 4, 16, dwd[0])
        c.rect(tx + 1, 12, tx + 3, 15, cha[4])
        c.px(tx + 1, 13, stl[4])  # forged iron knee strap

    # --- Tier 1 (Lower / Front) Projecting Spectator Bench Seat (x=2..61, y=15..29) ---
    c.rect(2, 15, 61, 23, dwd[0])
    # 3/4 Top seat planks of Lower Tier (2 wide timber planks: y=16..18 and y=19..20)
    for y in range(16, 21):
        is_seam = (y == 18)
        for x in range(3, 61):
            if is_seam:
                col = dwd[2]
            else:
                joint = ((x + (9 if y < 18 else 23)) % 26 == 0 and 6 < x < 57)
                if joint:
                    col = flw[2]
                else:
                    bias = (61 - x) + (21 - y) * 3
                    if y == 16 and x < 50:
                        col = ced[6]  # crisp sunlit front-tier back bevel
                    elif bias > 40:
                        col = cha[7] if (x + y) % 6 != 0 else ced[5]
                    elif bias > 20:
                        col = cha[6] if (x + y) % 5 != 0 else flw[4]
                    else:
                        col = cha[5]
            c.px(x, y, col)
    c.vline(3, 16, 20, ced[6])

    # Small folded crimson tournament spectator banner/seat-cloth accent tossed casually on upper-left (x=11..17, y=5..12)
    c.rect(11, 5, 17, 10, red[3])
    c.hline(11, 17, 5, red[4])
    c.vline(11, 5, 10, org[4])
    c.vline(17, 5, 10, org[3])
    c.rect(11, 11, 17, 12, red[2])
    c.hline(12, 16, 12, org[4])

    # Iron bolt heads over the 4 trestles on lower seat
    for tx in trestle_xs:
        c.px(tx + 2, 17, kur[2])
        c.px(tx + 2, 19, kur[2])

    # Lower Tier Front Vertical Fascia Board (y=21..23)
    c.hline(3, 60, 21, cha[4])
    c.hline(3, 60, 22, flw[2])
    c.hline(3, 60, 23, dwd[0])

    # Four Heavy Grounded Front Trestle Legs + Iron Corner Brackets (y=22..29)
    for idx, tx in enumerate(trestle_xs):
        c.rect(tx, 22, tx + 4, 29, dwd[0])
        c.vline(tx + 1, 23, 28, cha[5] if idx < 2 else cha[4])
        c.vline(tx + 2, 23, 28, flw[3] if idx < 2 else flw[2])
        c.vline(tx + 3, 23, 28, wod[2])
        # Forged iron strap & bolt at leg-apron joint
        c.hline(tx + 1, tx + 3, 23, kur[2])
        c.px(tx + 2, 23, stl[5])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-trn-ring — 48x32px (3x2, Class C, decal)
# 비무대 경계 황금 백선 바닥 마크(바닥) — Walkable pale timber arena floorboards
# inlaid with crisp crimson boundary corner.
# ---------------------------------------------------------------------------
def make_trn_ring() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]

    # Class C flat walkable decal: zero elevation wall, zero drop shadow!
    # Outer mitered hardwood deck border (x=0..47, y=0..31 with 1px chamfered corners)
    for y in range(0, 32):
        plank_idx = y // 4
        is_plank_seam = (y % 4 == 3) and (0 < y < 31)
        for x in range(0, 48):
            # 1px clean corner chamfers so decal blends crisply on stage or ground tiles
            if (x in (0, 47)) and (y in (0, 31)):
                continue

            # Outer 1px flush darkwood inlay kerf
            if x in (0, 47) or y in (0, 31):
                c.px(x, y, flw[1])
                continue

            # Walkable pale seasoned cypress/cedar arena floorboards
            butt_joint = ((x + plank_idx * 13) % 19 == 0) and (2 < x < 45)
            if is_plank_seam:
                col = ced[2] if (x + y) % 7 != 0 else flw[2]
            elif butt_joint:
                col = ced[3]
            else:
                # Subtle top-left directional board sheen + wood grain fibers
                grain = (x * 3 + plank_idx * 7 + y * 5) % 11
                in_inner_arena = (x >= 14 and y <= 18)
                if in_inner_arena:
                    if grain == 0:
                        col = crm[6]
                    elif grain in (1, 2, 3):
                        col = crm[5]
                    elif grain in (4, 5, 6, 7):
                        col = ced[6]
                    else:
                        col = cha[7]
                else:
                    # Slightly warmer outer margin floorboards outside the boundary line
                    if grain in (0, 1):
                        col = ced[6]
                    elif grain in (2, 3, 4, 5):
                        col = ced[5]
                    else:
                        col = cha[6]

            # Tiny wooden dowel pegs flanking butt joints
            if ((x - 1 + plank_idx * 13) % 19 == 0 or (x + 1 + plank_idx * 13) % 19 == 0) and (y % 4 == 1) and (3 < x < 44):
                col = flw[3]

            c.px(x, y, col)

    # --- Inlaid Crisp Crimson-Lacquer & Gold-White Arena Boundary Corner ---
    # L-shaped boundary corner:
    #   Vertical leg: x = 7..13, y = 1..25
    #   Horizontal leg: x = 7..46, y = 19..25
    # Structure across the 7px band:
    #   outer white-gold line (1px) | gold fillet (1px) | 3px rich crimson lacquer | gold fillet (1px) | inner white-gold line (1px)
    for y in range(1, 26):
        for x in range(7, 47):
            in_vert = (7 <= x <= 13) and (1 <= y <= 25)
            in_horz = (7 <= x <= 46) and (19 <= y <= 25)
            if not (in_vert or in_horz):
                continue

            # Distance from outer-bottom-left corner edges (x=7 and y=25)
            dv = x - 7 if in_vert else 99
            dh = 25 - y if in_horz else 99
            # Inside the L-band, pick coordinate cleanly
            if in_vert and not in_horz:
                band_pos = dv  # 0..6 left-to-right
            elif in_horz and not in_vert:
                band_pos = dh  # 0..6 bottom-to-top
            else:
                # Corner intersection box (x=7..13, y=19..25): we'll carve an ornate golden fretwork medallion right after!
                band_pos = min(dv, dh)

            plank_groove = (y % 4 == 3)
            if band_pos in (0, 6):
                # Crisp inlaid white-ivory boundary line ("백선")
                col = kin[4] if plank_groove else wht[6]
            elif band_pos in (1, 5):
                # Gleaming golden brass inlay fillet ("황금선")
                col = org[3] if plank_groove else (org[5] if band_pos == 1 else org[4])
            else:
                # Rich inlaid vermilion-crimson lacquer core ("주칠 경계선", band_pos 2..4)
                if plank_groove:
                    col = red[1]
                elif band_pos == 2:
                    col = brk[5]  # top/outer lacquer sheen
                elif band_pos == 3:
                    col = red[3]
                else:
                    col = red[2]
            c.px(x, y, col)

    # --- Ornate Inlaid Golden Meander / Cloud-Key Corner Medallion (x=7..15, y=17..25) ---
    c.frame(7, 17, 15, 25, wht[6])
    c.frame(8, 18, 14, 24, org[5])
    c.rect(9, 19, 13, 23, red[2])
    # Golden fretwork key spiral inside corner square
    c.frame(10, 20, 12, 22, org[5])
    c.px(11, 21, wht[6])
    c.px(9, 21, org[4])
    c.px(13, 21, org[4])
    c.px(11, 19, org[4])
    c.px(11, 23, org[4])

    # Inner dashed ivory-gold fighter warning tick marks 3px inside the main boundary (x=17..45, y=16 and x=16, y=2..16)
    for tx in range(18, 45, 4):
        c.px(tx, 16, wht[6])
        c.px(tx + 1, 16, org[5])
    for ty in range(3, 16, 4):
        c.px(16, ty, wht[6])
        c.px(16, ty + 1, org[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-trn-stag", 4, 3, "Class A", make_trn_stag),
    ("mu-w02-trn-rank", 4, 3, "Class A", make_trn_rank),
    ("mu-w02-trn-seat", 4, 3, "Class A", make_trn_seat),
    ("mu-w02-trn-prize", 3, 2, "Class A", make_trn_prize),
    ("mu-w02-trn-drum", 3, 3, "Class A", make_trn_drum),
    ("mu-w02-trn-flag", 3, 3, "Class A", make_trn_flag),
    ("mu-w02-trn-reg", 3, 2, "Class A", make_trn_reg),
    ("mu-w02-trn-inc", 2, 3, "Class A", make_trn_inc),
    ("mu-w02-trn-bnch", 4, 2, "Class A", make_trn_bnch),
    ("mu-w02-trn-ring", 3, 2, "Class C (decal)", make_trn_ring),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b10 Martial Tournament Stage & Bleachers (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w02-", "")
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
