#!/usr/bin/env python3
"""OGv2 Phase 6 Worker 09: Starship Bridge, Medbay, Xenolab, Hydroponics & Crew Quarters (`sf_station`).

Pure 1-Pass Carbon Medium pixel-architect generator producing 6 strict 3/4 top-down sprites
locked to `fable-city.json` (pv=0, av=0, pure_black=0, zero text).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6" / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set_px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def box_frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def chamfer_rect(
        self, x0: int, y0: int, x1: int, y1: int, cut: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, c)

    def chamfer_outline(
        self, x0: int, y0: int, x1: int, y1: int, cut: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            lx, rx = x0 + inset, x1 - inset
            if y in (y0, y1):
                self.hline(lx, rx, y, c)
            else:
                self.set_px(lx, y, c)
                self.set_px(rx, y, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set_px(x, y, c)

    def ellipse_ring(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int], thickness: float = 0.22
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
                if 1.0 - thickness <= d <= 1.05:
                    self.set_px(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. sf-ogv2-captain-command-chair.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_captain_command_chair(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 48, R)
    kuro, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    navy, blue, glass, teal = R["navy"], R["blue"], R["glass"], R["teal"]
    yel, org, red, grn, asp = R["yellow"], R["orange"], R["red"], R["green"], R["asphalt"]

    # Ground contact shadow (bottom & bottom-right biased for top-left lighting)
    cv.chamfer_rect(4, 24, 45, 46, 8, asp[0])
    cv.chamfer_rect(3, 22, 44, 45, 8, kuro[0])

    # Raised octagonal metallic dais vertical skirt (y=36..44)
    for y in range(24, 45):
        dy_top = max(0, 22 - y)
        dy_bot = 44 - y
        inset = max(0, 8 - dy_bot)
        lx, rx = 3 + inset, 43 - inset
        for x in range(lx, rx + 1):
            # Left-lit, right-shaded metallic skirt
            if x < 14:
                col = steel[3]
            elif x < 31:
                col = steel[2]
            else:
                col = steel[1]
            cv.set_px(x, y, col)
        cv.set_px(lx, y, kuro[0])
        cv.set_px(rx, y, kuro[0])
    cv.hline(11, 35, 44, kuro[0])

    # Recessed cyan underglow strip along octagonal riser
    for y in range(37, 43):
        dy_bot = 44 - y
        inset = max(0, 8 - dy_bot)
        lx, rx = 4 + inset, 42 - inset
        if y == 41:
            cv.hline(lx + 1, rx - 1, y, glass[4])
        elif y == 42:
            cv.hline(lx + 1, rx - 1, y, teal[2])
    # Panel rivets / vertical ribs on front riser
    for rx_rib in (12, 17, 29, 34):
        cv.vline(rx_rib, 38, 43, kuro[1])

    # Dais 3/4 horizontal octagonal top deck (y=19..38, x=3..43) — broad visible top plane!
    cv.chamfer_rect(3, 19, 43, 38, 7, kuro[0])
    for y in range(20, 38):
        dy_top = y - 19
        dy_bot = 38 - y
        inset = max(0, 7 - min(dy_top, dy_bot))
        lx, rx = 4 + inset, 42 - inset
        for x in range(lx, rx + 1):
            # Subtle brushed titanium gradient (brighter top-left)
            d_light = (x - 8) + (y - 20) * 1.4
            if d_light < 14:
                col = steel[4]
            elif d_light < 30:
                col = steel[3]
            else:
                col = steel[2]
            cv.set_px(x, y, col)
    # Top-left octagonal bevel highlight & bottom-right inner bevel
    for i in range(7):
        cv.set_px(4 + (6 - i), 20 + i, steel[6])
        cv.set_px(42 - (6 - i), 20 + i, steel[4])
    cv.hline(11, 35, 20, steel[6])
    cv.hline(11, 35, 37, steel[5])

    # Glowing cyan tactical ring inlaid in deck top plane
    cv.chamfer_outline(8, 22, 38, 35, 5, kuro[2])
    cv.chamfer_outline(9, 23, 37, 34, 4, glass[4])
    cv.hline(14, 32, 23, glass[5])
    cv.hline(14, 32, 34, teal[4])
    # Radial deck seam lines
    cv.hline(5, 13, 28, kuro[2])
    cv.hline(33, 41, 28, kuro[2])

    # Front central boarding step (x=18..28, y=36..45)
    cv.rect(18, 37, 28, 45, kuro[0])
    cv.rect(19, 37, 27, 39, steel[4])   # Upper step tread (top plane)
    cv.hline(19, 27, 37, steel[6])
    cv.hline(19, 27, 39, glass[5])      # Step LED nose
    cv.rect(19, 40, 27, 41, steel[2])   # Riser
    cv.rect(19, 42, 27, 43, steel[3])   # Lower step tread
    cv.hline(19, 27, 42, yel[4])        # Caution stripe pixels
    for sx in (20, 22, 24, 26):
        cv.set_px(sx, 42, kuro[1])
    cv.hline(19, 27, 44, glass[4])

    # Pedestal swivel base under chair (x=19..27, y=29..33)
    cv.ellipse_fill(23, 31.5, 5.2, 2.4, kuro[1])
    cv.ellipse_fill(23, 31.0, 4.4, 1.9, steel[2])
    cv.rect(21, 28, 25, 32, steel[1])
    cv.vline(22, 28, 31, steel[4])

    # Flanking Holo-Projector Pylons on dais (Left x=8..13, Right x=33..38, y=23..31)
    for px0, side in ((8, -1), (34, 1)):
        cv.rect(px0, 24, px0 + 4, 31, kuro[0])
        cv.rect(px0 + 1, 24, px0 + 3, 26, cw[4])     # Pylon top plane
        cv.set_px(px0 + 2, 25, teal[5])              # Glowing holo emitter lens!
        cv.set_px(px0 + 1, 25, glass[6])
        cv.rect(px0 + 1, 27, px0 + 3, 30, steel[2] if side > 0 else steel[3])
        cv.set_px(px0 + 2, 29, glass[5])

    # Captain's High-Backed Command Throne (x=15..31, y=5..30)
    # Outer white/coolwhite armored shell backrest
    cv.chamfer_rect(16, 5, 30, 24, 3, kuro[0])
    cv.chamfer_rect(17, 6, 29, 23, 2, cw[3])
    # 3/4 Top rim of tall backrest (y=6..9) — crisp lit top plane
    cv.hline(19, 27, 6, wh[6])
    cv.hline(18, 28, 7, wh[5])
    cv.hline(17, 29, 8, cw[4])
    # Left light edge, right shaded edge of white shell
    cv.vline(17, 8, 22, wh[5])
    cv.vline(18, 9, 22, cw[4])
    cv.vline(29, 8, 22, cw[1])
    cv.vline(28, 9, 22, cw[2])
    # Gold/amber captain command crest pip at top of backrest (non-text chevron)
    cv.hline(22, 24, 7, yel[4])
    cv.set_px(23, 6, yel[5])

    # Recessed Navy Quilted Headrest & Lumbar Cushion (x=19..27, y=9..22)
    cv.rect(19, 9, 27, 22, navy[0])
    # Headrest cushion
    cv.rect(20, 10, 26, 13, navy[3])
    cv.hline(20, 26, 10, navy[5])
    cv.hline(20, 26, 13, navy[1])
    # Lumbar padded ribs
    for ry in (15, 18, 20):
        cv.hline(20, 26, ry, navy[4])
        cv.hline(20, 26, ry + 1, navy[2])
    cv.vline(20, 10, 21, blue[4])

    # Seat Cushion 3/4 Horizontal Top Plane (x=18..28, y=22..27) + Front Lip (y=28..29)
    cv.rect(17, 22, 29, 29, kuro[0])
    cv.rect(18, 22, 28, 26, navy[3])
    cv.hline(18, 27, 22, navy[4])
    cv.rect(19, 23, 26, 25, blue[3])
    cv.hline(19, 25, 23, blue[4])
    cv.vline(23, 23, 26, navy[2])  # Seat seam
    # Seat front waterfall bolster
    cv.hline(18, 28, 27, navy[2])
    cv.hline(18, 28, 28, navy[1])

    # Wide Sculpted Command Armrests (Left x=14..18, Right x=28..32, y=17..29)
    for ax0, is_left in ((14, True), (28, False)):
        cv.rect(ax0, 17, ax0 + 4, 28, kuro[0])
        # 3/4 horizontal top console pad of armrest (y=18..24)
        cv.rect(ax0 + 1, 18, ax0 + 3, 24, wh[5] if is_left else cw[4])
        cv.hline(ax0 + 1, ax0 + 3, 18, wh[6] if is_left else wh[5])
        # Mini illuminated tactical key pips on armrest top
        cv.set_px(ax0 + 2, 20, teal[5] if is_left else yel[5])
        cv.set_px(ax0 + 2, 22, org[4] if is_left else grn[5])
        cv.set_px(ax0 + 1, 23, glass[5])
        # Armrest front vertical face (y=25..27)
        cv.rect(ax0 + 1, 25, ax0 + 3, 27, cw[2] if is_left else cw[1])
        cv.set_px(ax0 + 2, 26, glass[5])

    # Curved Glowing Cyan Holographic HUD Wings (angled inward at y=9..23)
    # Left Wing (x=4..14, y=9..23): Star-sector tactical radar & orbit ring
    for x in range(5, 15):
        slope = (x - 5) // 3  # Angles down-right toward captain
        top_y = 9 + slope
        bot_y = 20 + slope
        cv.vline(x, top_y, bot_y, glass[1])
        cv.set_px(x, top_y, glass[6] if x % 2 == 0 else teal[5])
        cv.set_px(x, bot_y, teal[4])
        # Scanline shimmer
        for y in range(top_y + 1, bot_y):
            if (x + y) % 3 == 0:
                cv.set_px(x, y, glass[2])
    cv.vline(4, 9, 20, glass[5])
    cv.vline(14, 12, 23, teal[4])
    # Tactical orbit crosshairs & target blip inside left holo-wing
    cv.ellipse_ring(9.5, 15.5, 3.2, 3.2, teal[5], thickness=0.35)
    cv.set_px(9, 15, wh[6])
    cv.set_px(11, 14, yel[5])
    cv.set_px(7, 17, org[4])
    # Projection beam from left pylon lens (10,25) to wing bottom
    cv.line(10, 24, 8, 21, glass[4])
    cv.line(10, 24, 12, 22, teal[3])

    # Right Wing (x=32..42, y=9..23): Ship shield harmonics & energy bars
    for x in range(32, 42):
        slope = (41 - x) // 3
        top_y = 9 + slope
        bot_y = 20 + slope
        cv.vline(x, top_y, bot_y, glass[1])
        cv.set_px(x, top_y, glass[6] if x % 2 == 1 else teal[5])
        cv.set_px(x, bot_y, teal[4])
        for y in range(top_y + 1, bot_y):
            if (x + y) % 3 == 0:
                cv.set_px(x, y, glass[2])
    cv.vline(42, 9, 20, glass[5])
    cv.vline(32, 12, 23, teal[4])
    # Horizontal bar-graph diagnostics & shield diamond on right holo-wing
    cv.hline(34, 39, 13, teal[5])
    cv.hline(34, 40, 15, glass[6])
    cv.hline(34, 37, 17, grn[5])
    cv.hline(34, 38, 19, yel[4])
    cv.set_px(40, 17, org[4])
    # Projection beam from right pylon lens (36,25)
    cv.line(36, 24, 34, 22, teal[3])
    cv.line(36, 24, 38, 21, glass[4])

    return cv


# ---------------------------------------------------------------------------
# 2. sf-ogv2-autodoc-surgical-pod.png (64x48, 4x3)
# ---------------------------------------------------------------------------
def build_autodoc_surgical_pod(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(64, 48, R)
    kuro, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    navy, blue, glass, teal = R["navy"], R["blue"], R["glass"], R["teal"]
    grn, yel, org, red, asp = R["green"], R["yellow"], R["orange"], R["red"], R["asphalt"]

    # Ground shadow & heavy recessed plinth (x=5..60, y=38..45)
    cv.chamfer_rect(6, 26, 60, 45, 5, asp[0])
    cv.chamfer_rect(5, 25, 59, 44, 5, kuro[0])
    cv.chamfer_rect(7, 39, 57, 43, 3, kuro[1])
    cv.hline(11, 53, 42, glass[4])  # Sterile cyan floor-wash LED strip
    cv.hline(15, 49, 43, teal[2])

    # Rear diagnostic gantry support foot (behind capsule, x=28..36, y=12..19)
    cv.rect(28, 12, 36, 19, kuro[0])
    cv.rect(29, 13, 35, 18, cw[2])

    # Sleek White Capsule Bed Hull:
    # Front curved vertical chassis (y=29..41, x=4..58)
    cv.chamfer_rect(4, 20, 58, 41, 6, kuro[0])
    for y in range(29, 41):
        dy_bot = 41 - y
        inset = max(0, 5 - dy_bot)
        lx, rx = 5 + inset, 57 - inset
        for x in range(lx, rx + 1):
            if y <= 31:
                col = wh[4] if x < 42 else cw[3]
            elif y <= 36:
                col = cw[3] if x < 40 else cw[2]
            else:
                col = cw[2] if x < 38 else cw[1]
            cv.set_px(x, y, col)

    # Medical panel seams, life-support tubing ports & iconic Red Cross emblem on front hull
    cv.hline(8, 54, 31, wh[5])
    cv.hline(9, 53, 38, kuro[2])
    cv.vline(21, 31, 40, cw[1])
    cv.vline(42, 31, 40, cw[1])
    # Red Cross medical emblem badge (x=12..18, y=32..38) — pure symbol, zero text!
    cv.rect(12, 32, 18, 38, cw[1])
    cv.rect(13, 33, 17, 37, wh[6])
    cv.hline(14, 16, 35, red[3])
    cv.vline(15, 34, 36, red[3])
    cv.set_px(15, 35, red[4])
    # Right bay diagnostic fluid/cryo ports (x=45..53, y=33..37)
    cv.rect(45, 33, 53, 37, kuro[1])
    cv.rect(46, 34, 48, 36, teal[4])
    cv.set_px(47, 34, glass[6])
    cv.rect(50, 34, 52, 36, blue[4])
    cv.set_px(51, 34, glass[5])

    # Capsule Bed 3/4 Horizontal Top Plane (y=17..30, x=4..58) — wide clean top surface!
    cv.chamfer_rect(4, 17, 58, 30, 5, kuro[0])
    cv.chamfer_rect(5, 18, 57, 29, 4, wh[5])
    cv.hline(9, 53, 18, wh[6])
    cv.hline(8, 54, 29, cw[4])

    # Recessed Ergonomic Bio-Gel Mattress Bay (x=8..54, y=19..27)
    cv.chamfer_rect(8, 19, 54, 27, 3, cw[1])
    cv.chamfer_rect(9, 20, 53, 26, 2, blue[2])
    # Segmented sterile cyan-blue bio-gel mattress ribs
    for x in range(19, 52):
        col = glass[4] if (x - 19) % 5 != 0 else blue[2]
        cv.vline(x, 20, 26, col)
        if (x - 19) % 5 == 1:
            cv.set_px(x, 21, glass[5])
    cv.hline(20, 51, 20, glass[5])
    cv.hline(20, 51, 26, glass[2])

    # Contoured sterile pillow & cranial scanner halo on left head-end (x=10..18, y=20..26)
    cv.rect(10, 20, 17, 26, cw[3])
    cv.rect(11, 21, 16, 25, wh[6])
    cv.vline(18, 20, 26, teal[4])  # Cranial laser ring

    # Retracted Curved Glass Canopy Dome at Head-End (x=4..20, y=12..27)
    for y in range(12, 28):
        dy_top = max(0, 17 - y)
        dy_bot = max(0, y - 23)
        lx = 4 + (dy_top + dy_bot) // 2
        rx = 20 - dy_top // 2
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 12:
                cv.set_px(x, y, glass[1])
            elif y == 13 or x == lx + 1:
                cv.set_px(x, y, glass[5])
            elif (x + y) in (24, 25, 29):
                cv.set_px(x, y, wh[6])  # Crisp diagonal canopy specular gloss!
            elif y < 18:
                cv.set_px(x, y, glass[4])
            elif (x + y) % 2 == 0:
                cv.set_px(x, y, glass[3])

    # Central Arched Diagnostic Gantry Ring spanning over capsule (x=26..38, y=4..42)
    # Gantry Overhead Arch Top Plane (y=4..11, x=26..38)
    cv.chamfer_rect(26, 4, 38, 12, 3, kuro[0])
    cv.chamfer_rect(27, 5, 37, 10, 2, wh[5])
    cv.hline(29, 35, 5, wh[6])
    cv.hline(28, 36, 6, wh[6])
    # Glowing scanner array on underside of overhead arch (y=10..12)
    cv.rect(28, 10, 36, 11, kuro[1])
    cv.hline(29, 35, 11, teal[5])
    cv.set_px(32, 11, wh[6])
    # Subtle vertical diagnostic laser guide dots hitting mattress
    for ly in (14, 17, 20, 23):
        cv.set_px(32, ly, teal[5] if ly < 20 else wh[6])
    cv.ellipse_ring(32, 23, 2.5, 1.3, teal[5], thickness=0.45)

    # Gantry Front Arch Pillar curving down over front of pod (x=28..36, y=27..42)
    cv.rect(28, 27, 36, 42, kuro[0])
    cv.rect(29, 27, 35, 29, wh[6])    # Top curve over front lip
    cv.rect(29, 30, 35, 41, cw[4])
    cv.vline(29, 30, 41, wh[5])
    cv.vline(35, 30, 41, cw[2])
    # Diagnostic ring status spine on front pillar
    cv.rect(31, 31, 33, 39, kuro[1])
    cv.hline(31, 33, 32, teal[5])
    cv.hline(31, 33, 34, grn[5])
    cv.hline(31, 33, 36, yel[4])
    cv.hline(31, 33, 38, teal[4])

    # 2 Articulated Silver Robotic Surgical Arms!
    # Left Surgical Arm (mounts at x=26, y=8 -> elbow x=21, y=13 -> wrist x=24, y=19 -> laser tip x=26, y=22)
    cv.rect(24, 7, 27, 10, kuro[1])
    cv.rect(25, 8, 26, 9, steel[5])
    cv.line(25, 9, 21, 13, kuro[0])
    cv.line(26, 9, 22, 13, steel[6])
    cv.line(26, 10, 22, 14, steel[4])
    # Servo elbow joint
    cv.rect(20, 12, 23, 15, navy[1])
    cv.set_px(21, 13, teal[5])
    # Forearm down-right
    cv.line(21, 15, 25, 19, kuro[0])
    cv.line(22, 14, 26, 18, steel[6])
    cv.line(22, 15, 25, 18, steel[4])
    # Micro-laser scalpel head
    cv.rect(24, 18, 27, 20, steel[2])
    cv.set_px(25, 19, steel[6])
    cv.set_px(26, 21, teal[5])
    cv.set_px(26, 22, wh[6])

    # Right Surgical Arm (mounts at x=38, y=8 -> elbow x=44, y=13 -> wrist x=40, y=19 -> dual-prong suture head)
    cv.rect(37, 7, 40, 10, kuro[1])
    cv.rect(38, 8, 39, 9, steel[5])
    cv.line(39, 9, 44, 13, steel[6])
    cv.line(38, 10, 43, 14, steel[3])
    cv.line(39, 8, 45, 13, kuro[0])
    # Servo elbow joint
    cv.rect(43, 12, 46, 15, navy[1])
    cv.set_px(44, 13, grn[5])
    # Forearm down-left
    cv.line(43, 14, 39, 18, steel[5])
    cv.line(44, 15, 40, 19, steel[3])
    cv.line(45, 15, 41, 19, kuro[0])
    # Dual-prong bio-injector effector
    cv.rect(38, 18, 41, 20, steel[2])
    cv.set_px(39, 19, steel[6])
    cv.set_px(38, 21, grn[5])
    cv.set_px(40, 21, grn[5])

    # Floating Green Vital-Wave Holoscreen (x=44..59, y=4..16) + Projector Post (x=50..52, y=16..18)
    cv.rect(50, 15, 52, 18, steel[2])
    cv.set_px(51, 16, grn[5])
    # Screen panel
    cv.rect(44, 4, 59, 15, grn[0])
    cv.box_frame(44, 4, 59, 15, grn[4])
    cv.hline(45, 58, 4, grn[5])
    cv.set_px(44, 4, teal[5])
    cv.set_px(59, 4, teal[5])
    # Subtle grid baseline inside holoscreen
    cv.hline(45, 58, 11, grn[1])
    cv.vline(49, 5, 14, grn[1])
    cv.vline(54, 5, 14, grn[1])
    # Crisp ECG Heartbeat Vital Waveform (left to right, zero letters!)
    ecg_pts = [
        (45, 11), (46, 11), (47, 10), (48, 11),
        (49, 13), (50, 6), (51, 9), (52, 12),
        (53, 11), (54, 10), (55, 11), (56, 7), (57, 11), (58, 11),
    ]
    for i in range(len(ecg_pts) - 1):
        cv.line(ecg_pts[i][0], ecg_pts[i][1], ecg_pts[i + 1][0], ecg_pts[i + 1][1], grn[5])
    # Peak pulse highlights & mini status bars at bottom of holo
    cv.set_px(50, 6, wh[6])
    cv.set_px(56, 7, yel[5])
    cv.hline(46, 48, 13, teal[5])
    cv.hline(54, 57, 13, yel[4])

    return cv


# ---------------------------------------------------------------------------
# 3. sf-ogv2-xeno-containment-cell.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_xeno_containment_cell(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 48, R)
    kuro, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    ink, glass, teal, pink = R["ink"], R["glass"], R["teal"], R["pink"]
    red, org, yel, grn, asp = R["red"], R["orange"], R["yellow"], R["green"], R["asphalt"]

    # Ground shadow
    cv.chamfer_rect(7, 34, 42, 46, 6, asp[0])
    cv.chamfer_rect(6, 33, 41, 45, 6, kuro[0])

    # Heavy Titanium Base Pedestal Front Skirt (x=7..40, y=35..44)
    for y in range(35, 45):
        dy_bot = 44 - y
        inset = max(0, 5 - dy_bot)
        lx, rx = 7 + inset, 40 - inset
        for x in range(lx, rx + 1):
            if x < 16:
                col = steel[3]
            elif x < 31:
                col = steel[2]
            else:
                col = steel[1]
            cv.set_px(x, y, col)
        cv.set_px(lx, y, kuro[0])
        cv.set_px(rx, y, kuro[0])
    cv.hline(12, 35, 44, kuro[0])

    # Yellow/dark hazard chevrons on left & right base flanges + central bio-containment console
    for hx in range(10, 16):
        cv.set_px(hx, 39, yel[4] if hx % 2 == 0 else kuro[1])
        cv.set_px(hx, 40, yel[3] if (hx + 1) % 2 == 0 else kuro[1])
    for hx in range(32, 38):
        cv.set_px(hx, 39, yel[4] if hx % 2 == 0 else kuro[1])
        cv.set_px(hx, 40, yel[3] if (hx + 1) % 2 == 0 else kuro[1])
    # Central pressure & field-integrity readout panel (x=18..29, y=38..43)
    cv.rect(18, 38, 29, 43, kuro[1])
    cv.hline(19, 28, 39, teal[5])
    cv.hline(19, 24, 41, grn[5])
    cv.set_px(26, 41, yel[5])
    cv.set_px(28, 41, org[4])

    # Heavy Titanium Base 3/4 Top Ring Plane (x=7..40, y=29..37)
    cv.chamfer_rect(7, 29, 40, 37, 5, kuro[0])
    cv.chamfer_rect(8, 30, 39, 36, 4, steel[4])
    cv.hline(12, 35, 30, steel[6])
    cv.hline(12, 35, 36, steel[5])
    # Clamping bolts on 4 corners of base top ring
    for bx, by in ((11, 32), (36, 32), (11, 35), (36, 35)):
        cv.set_px(bx, by, kuro[1])
        cv.set_px(bx, by - 1, wh[5])

    # Left & Right Reinforced Titanium Pylons with Cyan Conduit Pipes (x=8..11 & x=36..39, y=10..33)
    for px0, is_left in ((8, True), (36, False)):
        cv.rect(px0, 10, px0 + 3, 33, kuro[0])
        cv.rect(px0 + 1, 11, px0 + 2, 32, steel[4] if is_left else steel[2])
        # Glowing power conduit spine
        conduit_x = px0 + 2 if is_left else px0 + 1
        for cy in range(13, 31):
            cv.set_px(conduit_x, cy, teal[5] if cy % 3 != 0 else glass[3])
        # Strut clamp bands
        for by in (15, 22, 28):
            cv.hline(px0, px0 + 3, by, steel[5] if is_left else steel[3])

    # Cyan Force-Field Containment Cylinder (x=12..35, y=10..35)
    # Deep interior cylinder cavity (binary alpha 255!)
    for y in range(11, 35):
        for x in range(12, 36):
            if x in (12, 35):
                col = teal[4]
            elif x in (13, 14):
                col = glass[2]
            elif x in (33, 34):
                col = glass[1]
            else:
                col = glass[0] if (x + y) % 5 != 0 else ink[0]
            cv.set_px(x, y, col)

    # Recessed glowing emitter dish at bottom of cylinder (x=12..35, y=31..35)
    cv.ellipse_fill(23.5, 33.0, 11.2, 2.4, ink[1])
    cv.ellipse_ring(23.5, 33.0, 10.5, 2.2, teal[4], thickness=0.3)
    cv.ellipse_fill(23.5, 33.2, 7.5, 1.5, ink[0])

    # Glowing Purple/Coral Alien Crystalline Flora Specimen inside chamber!
    # Organic alien dark-violet root mound (y=31..34)
    cv.ellipse_fill(23.5, 32.8, 6.0, 1.6, ink[2])
    cv.hline(19, 28, 32, pink[1])

    # Branching Coral-Orange Bioluminescent Tendrils (right & background, x=23..32, y=17..32)
    cv.line(25, 32, 29, 24, red[2])
    cv.line(26, 32, 30, 24, org[3])
    cv.line(29, 24, 31, 19, org[4])
    cv.line(28, 26, 26, 20, red[4])
    # Glowing spore bulbs on coral tips
    for sx, sy in ((31, 18), (26, 19), (30, 23)):
        cv.rect(sx - 1, sy - 1, sx + 1, sy + 1, org[4])
        cv.set_px(sx, sy, yel[5])
        cv.set_px(sx - 1, sy - 1, red[4])

    # Central & Left Magenta/Violet Crystalline Spires (x=16..26, y=14..32)
    # Tall main central crystal spire (tilted slightly left, x=21..25, y=14..32)
    for y in range(14, 33):
        half_w = max(0, min(3, (y - 13) // 3))
        cx = 22 + (y - 14) // 9
        for x in range(cx - half_w, cx + half_w + 1):
            if x < cx:
                col = pink[4] if y < 23 else pink[3]
            elif x == cx:
                col = pink[5] if y < 20 else pink[4]
            else:
                col = pink[2] if y < 25 else pink[1]
            cv.set_px(x, y, col)
    cv.vline(22, 15, 24, wh[6])  # Razor crystal specular ridge!

    # Secondary angled left crystal shard (x=16..21, y=19..32)
    cv.line(20, 32, 16, 20, pink[3])
    cv.line(21, 32, 17, 20, pink[4])
    cv.line(21, 31, 18, 22, pink[2])
    cv.line(17, 21, 18, 25, pink[5])
    cv.set_px(16, 20, wh[6])

    # Right lower crystal cluster (x=25..28, y=26..32)
    cv.line(25, 32, 28, 26, pink[3])
    cv.line(24, 32, 27, 26, pink[4])
    cv.set_px(27, 26, pink[5])

    # Floating bioluminescent spore motes inside force-field
    for mx, my, mc in ((15, 16, teal[5]), (19, 15, pink[5]), (28, 15, yel[5]), (16, 27, teal[5]), (32, 28, pink[4])):
        cv.set_px(mx, my, mc)

    # Foreground Force-Field Harmonics & Specular Cylinder Streaks
    for ry in (17, 25):
        for rx in range(13, 35, 2):
            cv.set_px(rx, ry + (1 if 18 <= rx <= 29 else 0), glass[4] if rx < 28 else teal[3])
    # Crisp vertical specular glass/energy streaks on front-left & front-right
    cv.vline(14, 13, 32, glass[5])
    cv.vline(15, 14, 29, glass[6])
    cv.vline(15, 16, 21, wh[6])
    cv.vline(33, 14, 31, glass[4])

    # Heavy Top Emitter Crown (x=8..39, y=2..13) — clear 3/4 horizontal top plane!
    cv.chamfer_rect(8, 2, 39, 13, 5, kuro[0])
    # Underside emitter lip (y=10..12)
    cv.chamfer_rect(9, 9, 38, 12, 3, steel[2])
    cv.hline(13, 34, 12, teal[5])
    for ex in (15, 19, 24, 28, 32):
        cv.set_px(ex, 12, wh[6])
    # 3/4 Top Dome Plane of Emitter (y=3..10, x=9..38)
    cv.chamfer_rect(9, 3, 38, 10, 4, steel[4])
    cv.hline(13, 34, 3, wh[5])
    cv.chamfer_rect(12, 4, 35, 9, 3, cw[4])
    # Central glowing energy core inset on top plane (x=17..30, y=5..8)
    cv.chamfer_rect(17, 5, 30, 8, 2, kuro[1])
    cv.rect(19, 6, 28, 7, teal[4])
    cv.hline(21, 26, 6, glass[6])
    cv.set_px(23, 6, wh[6])

    return cv


# ---------------------------------------------------------------------------
# 4. sf-ogv2-hydroponics-vertical-rack.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_hydroponics_vertical_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 48, R)
    kuro, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    glass, teal, pink = R["glass"], R["teal"], R["pink"]
    fol, grn, yel, org, asp = R["foliage"], R["green"], R["yellow"], R["orange"], R["asphalt"]

    # Ground shadow
    cv.rect(5, 42, 45, 46, asp[0])
    cv.rect(4, 41, 44, 45, kuro[0])

    # Outer Rack Frame Envelope (x=4..43, y=3..44)
    cv.rect(4, 3, 43, 44, kuro[0])

    # 3/4 Top Canopy Deck Plane (y=4..10, x=5..42) — clear horizontal top surface!
    cv.rect(5, 4, 42, 9, cw[4])
    cv.hline(5, 42, 4, wh[6])
    cv.hline(5, 42, 5, wh[5])
    cv.hline(5, 42, 9, wh[6])   # Front top edge bevel
    cv.hline(5, 42, 10, cw[2])  # Header fascia
    # Top ventilation louvers & power ballast module on top deck
    for vx in range(8, 26, 3):
        cv.hline(vx, vx + 1, 6, cw[2])
        cv.hline(vx, vx + 1, 7, steel[2])
    cv.rect(29, 5, 39, 8, steel[2])
    cv.rect(30, 6, 38, 7, steel[4])
    cv.set_px(31, 6, grn[5])
    cv.set_px(33, 6, teal[5])
    cv.set_px(36, 6, pink[4])

    # Lower Nutrient Tank & Dosing Pump Base (y=36..43, x=5..42)
    cv.rect(5, 36, 42, 43, cw[3])
    cv.hline(5, 42, 36, wh[5])
    cv.hline(5, 42, 43, steel[1])
    # Illuminated Cyan-Teal Nutrient Reservoir Window (x=8..29, y=38..42)
    cv.rect(8, 37, 29, 42, kuro[1])
    cv.rect(9, 38, 28, 41, teal[2])
    cv.hline(9, 28, 39, glass[5])  # Bright liquid meniscus line!
    cv.rect(9, 40, 28, 41, teal[3])
    # Rising oxygen bubbles inside tank
    for bx, by in ((12, 40), (16, 41), (21, 40), (25, 41)):
        cv.set_px(bx, by, glass[6])
    # Digital Nutrient Dosing & pH Pump Module (x=31..39, y=37..42)
    cv.rect(31, 37, 39, 42, kuro[1])
    cv.hline(32, 35, 38, grn[5])
    cv.hline(32, 36, 40, teal[5])
    cv.set_px(38, 38, yel[5])
    cv.set_px(38, 40, pink[4])

    # 3 Aeroponic Grow Tiers (Tier 1: y=11..18, Tier 2: y=19..26, Tier 3: y=27..35)
    tiers = [
        (11, 18, "lettuce"),
        (19, 26, "herbs"),
        (27, 35, "microgreens"),
    ]
    for ty0, ty1, crop in tiers:
        # Dark recessed back cavity
        cv.rect(7, ty0, 40, ty1 - 2, fol[0])
        # Rear structural posts visible in cavity
        cv.vline(8, ty0, ty1 - 2, steel[2])
        cv.vline(39, ty0, ty1 - 2, steel[1])

        # Overhead Glowing Magenta & Cyan Grow-Light Strip (ty0..ty0+1)
        for lx in range(8, 40):
            if (lx // 4) % 2 == 0:
                cv.set_px(lx, ty0, pink[5] if lx % 2 == 0 else pink[4])
                cv.set_px(lx, ty0 + 1, pink[2])
            else:
                cv.set_px(lx, ty0, glass[6] if lx % 2 == 0 else teal[5])
                cv.set_px(lx, ty0 + 1, teal[2])

        # Lush 3/4 Hydroponic Crops sitting in horizontal tray plane!
        if crop == "lettuce":
            # 5 plump crinkly space-lettuce rosettes
            for cx in (11, 17, 23, 29, 35):
                cv.ellipse_fill(cx, ty0 + 4.2, 2.8, 2.1, fol[3])
                cv.ellipse_fill(cx - 0.3, ty0 + 3.8, 2.1, 1.5, fol[5])
                cv.set_px(cx - 1, ty0 + 3, fol[6])
                cv.set_px(cx + 1, ty0 + 3, grn[5])
                cv.set_px(cx, ty0 + 2, pink[4] if cx % 2 == 1 else fol[6])  # Grow-light rim tint!
                cv.set_px(cx + 2, ty0 + 5, fol[2])
        elif crop == "herbs":
            # Dense bushy emerald basil & ruby-veined space chard
            for lx in range(9, 39):
                h_var = (lx * 7) % 3
                cv.vline(lx, ty0 + 2 + (h_var // 2), ty1 - 2, fol[2 + h_var])
                if lx % 3 == 0:
                    cv.set_px(lx, ty0 + 2, grn[5])
                    cv.set_px(lx, ty0 + 3, fol[5])
                elif lx % 5 == 0:
                    cv.set_px(lx, ty0 + 3, pink[4])  # Red-vein chard accent!
                    cv.set_px(lx, ty0 + 4, pink[3])
                else:
                    cv.set_px(lx, ty0 + 3, fol[6] if lx % 2 == 0 else fol[4])
        else:
            # Neat rows of vibrant microgreens in aeroponic net-cups
            cv.hline(8, 39, ty1 - 3, kuro[2])  # Tray substrate grid
            for rx in (10, 15, 20, 25, 30, 35):
                cv.rect(rx, ty0 + 3, rx + 3, ty1 - 3, fol[4])
                cv.hline(rx, rx + 2, ty0 + 3, fol[6])
                cv.set_px(rx + 1, ty0 + 2, grn[5])
                cv.set_px(rx + 3, ty0 + 4, fol[2])

        # Tray 3/4 Front Lip & Misting Rail (ty1-1 .. ty1)
        cv.hline(7, 40, ty1 - 1, wh[5])
        cv.hline(7, 40, ty1, cw[3])
        for mx in (12, 24, 36):
            cv.set_px(mx, ty1, teal[4])

    # White Alloy Vertical Corner Posts (Left x=5..6, Right x=41..42) + Blue Nutrient Standpipe
    cv.rect(5, 10, 6, 43, wh[5])
    cv.vline(6, 10, 43, cw[3])
    cv.rect(41, 10, 42, 43, cw[3])
    cv.vline(42, 10, 43, cw[2])
    # Vertical transparent cyan nutrient feed manifold along right post (x=40, y=10..36)
    for py in range(10, 36):
        cv.set_px(40, py, teal[4] if py % 4 != 0 else glass[6])

    return cv


# ---------------------------------------------------------------------------
# 5. sf-ogv2-hypersleep-bunk-wall.png (64x48, 4x3)
# ---------------------------------------------------------------------------
def build_hypersleep_bunk_wall(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(64, 48, R)
    kuro, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    navy, blue, glass, teal = R["navy"], R["blue"], R["glass"], R["teal"]
    crm, yel, org, grn, asp = R["cream"], R["yellow"], R["orange"], R["green"], R["asphalt"]

    # Ground contact shadow
    cv.rect(4, 42, 61, 46, asp[0])
    cv.rect(3, 41, 60, 45, kuro[0])

    # Outer Modular Bulkhead Silhouette (x=3..60, y=3..44)
    cv.chamfer_rect(3, 3, 60, 44, 2, kuro[0])

    # Clear 3/4 Horizontal Top Overhead Bulkhead Plane (y=4..12, x=4..59)
    cv.rect(4, 4, 59, 11, cw[4])
    cv.hline(5, 58, 4, wh[6])
    cv.hline(4, 59, 5, wh[5])
    cv.hline(4, 59, 11, wh[6])  # Crisp front bevel between top & front face!
    cv.hline(4, 59, 12, cw[2])
    # Modular roof seam lines & recessed air-handling unit on top plane
    cv.vline(24, 4, 11, cw[2])
    cv.vline(43, 4, 11, cw[2])
    cv.rect(8, 6, 21, 9, steel[2])
    for gx in range(9, 21, 2):
        cv.vline(gx, 7, 8, kuro[1])
    # Overhead life-support manifold over locker side
    cv.rect(46, 6, 56, 9, steel[3])
    cv.hline(47, 55, 7, glass[5])

    # Main Front Modular White Bulkhead Face (y=13..43, x=4..59)
    cv.rect(4, 13, 59, 43, cw[4])
    cv.vline(4, 12, 43, wh[5])
    cv.vline(59, 12, 43, cw[2])
    # Base plinth kickplate (y=42..43)
    cv.rect(4, 42, 59, 43, steel[2])
    cv.hline(6, 40, 43, glass[4])  # Night-watch floor guide LED

    # Helper for Upper & Lower Recessed Lit Capsule Berths (x=6..39)
    for pod_idx, (py0, py1) in enumerate(((14, 26), (28, 40))):
        # Chamfered capsule bezel frame
        cv.chamfer_rect(6, py0, 39, py1, 3, cw[1])
        # Recessed dark navy interior wall & ceiling
        cv.chamfer_rect(7, py0 + 1, 38, py1 - 1, 2, navy[0])
        cv.rect(9, py0 + 2, 36, py0 + 5, navy[1])

        # Warm-cyan & soft-cream overhead capsule reading light strip!
        cv.hline(11, 33, py0 + 1, glass[6])
        cv.hline(13, 29, py0 + 2, crm[5])

        # Personal wall console at foot of berth (x=34..37)
        cv.rect(34, py0 + 3, 37, py0 + 6, kuro[1])
        cv.set_px(35, py0 + 4, teal[5])
        cv.set_px(36, py0 + 4, grn[5] if pod_idx == 0 else yel[5])
        cv.hline(35, 36, py0 + 5, glass[4])

        # 3/4 Horizontal Mattress & Quilted Blue Bedding Plane (py1-6 .. py1-2)
        my0, my1 = py1 - 6, py1 - 2
        # Crisp white contoured pillow on left (x=8..14)
        cv.rect(8, my0, 14, my1, cw[3])
        cv.rect(9, my0, 13, my1 - 1, wh[6])
        cv.hline(9, 13, my1, cw[2])
        # Folded white top-sheet cuff (x=15..16)
        cv.rect(15, my0, 16, my1, wh[5])
        cv.vline(15, my0, my1 - 1, wh[6])
        # Starship Blue Quilted Blanket/Duvet (x=17..37, my0..my1)
        for x in range(17, 38):
            rib = (x - 17) % 4
            top_c = blue[4] if rib in (0, 1) else blue[3]
            mid_c = blue[3] if rib != 3 else blue[2]
            cv.set_px(x, my0, blue[5] if rib == 1 else top_c)
            for y in range(my0 + 1, my1):
                cv.set_px(x, y, mid_c)
            cv.set_px(x, my1, navy[2])

        # Capsule Bottom Front Safety Lip & Status Pip (py1-1 .. py1)
        cv.hline(8, 37, py1 - 1, wh[5])
        cv.hline(9, 36, py1, cw[3])
        cv.hline(18, 27, py1, glass[5])  # Berth occupancy light bar

    # Integrated Chrome Bunk Ladder on Divider Column (x=40..43, y=14..42)
    cv.vline(40, 15, 42, steel[5])
    cv.vline(43, 15, 42, steel[4])
    cv.vline(41, 15, 42, cw[2])  # Subtle shadow behind ladder
    for rung_y in range(17, 41, 4):
        cv.hline(40, 43, rung_y, wh[6])
        cv.hline(40, 43, rung_y + 1, steel[2])

    # Right Section: Crew Gear Locker (x=44..58, y=13..41)
    cv.vline(44, 12, 43, kuro[2])  # Modular bay seam
    # Recessed locker door frame (x=46..57, y=14..40)
    cv.rect(46, 14, 57, 40, cw[1])
    cv.rect(47, 15, 56, 39, cw[3])
    cv.vline(47, 15, 39, wh[5])
    cv.hline(47, 56, 15, wh[5])

    # Upper locker ventilation louvers (x=49..54, y=17..20)
    for ly in (17, 19):
        cv.hline(49, 54, ly, steel[1])
        cv.hline(49, 54, ly + 1, wh[5])

    # Starfleet-style color division band across locker (y=22..23, zero text!)
    cv.hline(47, 56, 22, blue[3])
    cv.hline(47, 56, 23, navy[2])
    cv.hline(53, 55, 22, yel[4])  # Rank/division gold pip

    # Biometric Palm/Keycard Pad & Recessed Handle (y=25..30)
    cv.rect(48, 25, 50, 29, kuro[1])
    cv.set_px(49, 26, teal[5])
    cv.set_px(49, 27, glass[6])
    cv.set_px(49, 28, grn[5])
    cv.vline(52, 25, 30, steel[1])
    cv.vline(53, 25, 30, wh[5])

    # Lower boot storage drawer seam (y=34)
    cv.hline(47, 56, 34, cw[1])
    cv.hline(47, 56, 35, wh[5])
    cv.hline(50, 53, 37, steel[2])

    return cv


# ---------------------------------------------------------------------------
# 6. sf-ogv2-replicator-galley.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_replicator_galley(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 32, R)
    kuro, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    glass, teal, blue, pink = R["glass"], R["teal"], R["blue"], R["pink"]
    fol, grn, yel, org, red, asp = R["foliage"], R["green"], R["yellow"], R["orange"], R["red"], R["asphalt"]

    # Ground shadow
    cv.rect(4, 28, 45, 30, asp[0])
    cv.rect(3, 27, 44, 29, kuro[0])

    # Upper Synthesizer Hutch Envelope (x=3..44, y=2..18)
    cv.chamfer_rect(3, 2, 44, 18, 2, kuro[0])

    # Clear 3/4 Top Hood Plane (y=3..8, x=4..43)
    cv.rect(4, 3, 43, 7, steel[4])
    cv.hline(5, 42, 3, steel[6])
    cv.hline(4, 43, 4, cw[5])
    cv.hline(4, 43, 7, wh[6])  # Crisp front top bevel
    # Molecular pattern-buffer coil module on top hood (x=8..27, y=4..6)
    cv.rect(8, 4, 27, 6, kuro[2])
    for cx in range(9, 27, 2):
        cv.vline(cx, 4, 5, teal[4] if cx < 20 else glass[5])
    cv.rect(32, 4, 40, 6, steel[2])
    cv.set_px(34, 5, grn[5])
    cv.set_px(38, 5, yel[4])

    # Upper Front Brushed-Alloy Body (y=8..17, x=4..43)
    cv.rect(4, 8, 43, 17, cw[3])
    cv.vline(4, 8, 17, wh[5])
    cv.vline(43, 8, 17, steel[2])

    # Glowing Cyan Synthesis Alcove (x=6..27, y=8..17)
    cv.rect(6, 8, 27, 17, kuro[1])
    cv.rect(7, 9, 26, 16, glass[0])
    # Ceiling emitter grid & downward materialization rays!
    cv.hline(8, 25, 9, glass[6])
    for ex in range(9, 25, 2):
        cv.set_px(ex, 9, wh[6])
        cv.vline(ex, 10, 12, teal[4] if ex % 4 == 1 else glass[4])
    # Shimmering cyan energy sparkles around food tray
    for sx, sy in ((8, 12), (12, 11), (18, 11), (23, 12), (25, 14)):
        cv.set_px(sx, sy, glass[6] if (sx + sy) % 2 == 0 else teal[5])

    # Materializing Hot Meal Tray inside alcove (x=9..24, y=13..16)
    cv.rect(9, 15, 24, 16, steel[5])   # Metallic food tray rim
    cv.hline(10, 23, 14, steel[3])     # Tray surface
    # Savory golden-orange protein/omelet main dish (x=10..15, y=12..14)
    cv.rect(10, 13, 15, 14, org[4])
    cv.hline(11, 14, 12, yel[5])
    cv.set_px(12, 13, red[4])          # Sauce glaze
    # Crisp green space-salad compartment (x=16..19, y=12..14)
    cv.rect(16, 13, 19, 14, fol[4])
    cv.hline(17, 18, 12, fol[6])
    # Hot soup bowl on right of tray (x=20..23, y=12..14)
    cv.rect(20, 13, 23, 14, wh[5])
    cv.hline(21, 22, 12, org[3])
    cv.set_px(21, 10, wh[6])           # Tiny steam pixel!

    # Center Touch Menu Selector Pad (x=29..32, y=9..15, zero letters!)
    cv.rect(29, 9, 32, 15, kuro[1])
    cv.set_px(30, 10, teal[5])
    cv.set_px(31, 10, glass[5])
    cv.set_px(30, 12, org[4])
    cv.set_px(31, 12, grn[5])
    cv.set_px(30, 14, pink[4])
    cv.set_px(31, 14, yel[5])

    # Right Beverage Dispenser Niche (x=34..41, y=9..17)
    cv.rect(34, 9, 41, 17, kuro[1])
    cv.rect(35, 10, 40, 16, kuro[2])
    # Dual chrome beverage nozzles at top
    cv.rect(36, 10, 37, 11, steel[6])
    cv.rect(39, 10, 39, 11, steel[5])
    cv.set_px(36, 12, org[4])          # Pouring amber stream!
    # Insulated white/blue space-mug on drip grate (x=35..38, y=13..16)
    cv.rect(35, 13, 38, 16, wh[5])
    cv.hline(36, 37, 13, org[4])       # Hot beverage surface
    cv.vline(38, 14, 15, blue[4])      # Mug stripe/handle
    cv.hline(35, 40, 16, steel[4])     # Drip tray grate

    # Projecting 3/4 Horizontal Galley Countertop (x=2..45, y=18..21)
    cv.rect(2, 17, 45, 21, kuro[0])
    cv.rect(3, 18, 44, 20, cw[4])
    cv.hline(3, 44, 18, wh[6])
    cv.hline(3, 44, 20, wh[5])
    # Tray slide rail grooves on countertop
    cv.hline(7, 26, 19, steel[3])

    # Lower Galley Matter-Cartridge Cabinet (x=3..44, y=21..28)
    cv.rect(3, 21, 44, 28, kuro[0])
    cv.rect(4, 22, 43, 27, steel[3])
    # Cyan under-counter LED strip (y=21)
    cv.hline(5, 42, 21, glass[5])
    # Left & Right recessed cabinet doors + matter-cartridge status gauge
    cv.rect(6, 23, 22, 27, cw[2])
    cv.hline(7, 21, 23, cw[4])
    cv.hline(12, 16, 24, steel[1])     # Recessed pull handle
    cv.rect(24, 23, 41, 27, cw[2])
    cv.hline(25, 40, 23, cw[4])
    cv.hline(27, 31, 24, steel[1])
    # Matter-cartridge level window (x=35..39, y=24..26)
    cv.rect(35, 24, 39, 26, kuro[1])
    cv.hline(36, 38, 25, teal[5])
    cv.set_px(39, 25, grn[5])
    # Dark recessed toe-kick (y=28)
    cv.hline(4, 43, 28, kuro[1])

    return cv


def main() -> None:
    ramps = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("sf-ogv2-captain-command-chair.png", build_captain_command_chair),
        ("sf-ogv2-autodoc-surgical-pod.png", build_autodoc_surgical_pod),
        ("sf-ogv2-xeno-containment-cell.png", build_xeno_containment_cell),
        ("sf-ogv2-hydroponics-vertical-rack.png", build_hydroponics_vertical_rack),
        ("sf-ogv2-hypersleep-bunk-wall.png", build_hypersleep_bunk_wall),
        ("sf-ogv2-replicator-galley.png", build_replicator_galley),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_ok = True
    for filename, builder in specs:
        out_path = OUT_DIR / filename
        cv = builder(ramps)
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL {rep.errors}"
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
