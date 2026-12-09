#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b05
(학교 괴담·하나코상·인체모형·해골표본·피아노·베토벤액자·심야칠판·전신거울·소각로·책상·분필결계 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in live people (inanimate science-room teaching models & framed portraits only)
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(rx, 0.01)) ** 2 + ((y - cy) / max(ry, 0.01)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j17-hanako-stall-3 (4x3 = 64x48, Class A)
# Eerie dim-lit Japanese school restroom wooden stall row with the third
# crimson-numbered stall door ominously cracked ajar.
# ---------------------------------------------------------------------------
def gen_hanako_stall_3() -> None:
    c = PixelCanvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    tl = P["tile"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    ak = P["aka"]
    yl = P["yellow"]
    bl = P["blue"]

    # Ground shadow & dim school restroom floor strip underneath the stall clearance gap
    c.rect(4, 43, 60, 45, kr[0])
    c.rect(5, 39, 59, 43, tl[0])
    # Restroom floor tile grid lines visible under stall doors
    for gx in range(7, 59, 6):
        c.vline(gx, 39, 43, ik[0])
    c.hline(5, 59, 41, ik[0])

    # 3/4 Top-Down Open-Topped Restroom Cubicle Enclosure (y=3..11)
    # Back restroom tiled wall top thickness (y=2..4)
    c.rect(3, 2, 60, 4, tl[2])
    c.hline(3, 60, 2, tl[0])
    c.hline(4, 59, 3, tl[3])
    c.hline(4, 59, 4, tl[1])

    # Deep dark interior cubicle ceilings/voids viewed from 3/4 above (y=5..10)
    c.rect(5, 5, 58, 10, kr[0])
    # Faint cold restroom wall tiles visible on upper back wall inside each cubicle
    for sx1, sx2 in ((6, 20), (24, 38), (42, 57)):
        c.rect(sx1, 5, sx2, 6, tl[1])
        c.hline(sx1, sx2, 7, tl[0])
        for tx in range(sx1 + 3, sx2, 4):
            c.vline(tx, 5, 7, ik[0])

    # Orthographic vertical 2px wooden partition walls receding front-to-back (x=3..4, 21..22, 39..40, 59..60)
    for px0 in (3, 21, 39, 59):
        c.rect(px0, 3, px0 + 1, 10, wd[3])
        c.vline(px0, 3, 10, wd[4])
        c.vline(px0 + 1, 3, 10, dw[3])
    c.vline(3, 2, 43, dw[0])
    c.vline(60, 2, 43, dw[0])

    # Front wooden header lintel beam (y=9..12): crisp 3/4 top edge + front molding + shadow
    c.hline(4, 59, 9, cd[3])
    c.hline(4, 59, 10, cd[4])
    c.hline(4, 59, 11, wd[2])
    c.hline(4, 59, 12, dw[0])

    # Four vertical structural stall posts (front face y=11..44)
    for px0 in (4, 21, 39, 58):
        c.rect(px0, 11, px0 + 1, 43, wd[2])
        c.vline(px0, 11, 43, wd[3])
        c.vline(px0 + 1, 11, 43, dw[2])
        # Chrome/steel floor mounting shoe at bottom of each post
        c.rect(px0, 42, px0 + 1, 44, st[3])
        c.px(px0, 42, st[5])
        c.hline(px0, px0 + 1, 44, st[0])

    # Helper for closed wooden Showa stall doors (Stall 1: x=6..20, Stall 2: x=23..38)
    def draw_closed_stall_door(x1: int, x2: int, num: int, occupied: bool) -> None:
        # Outer door leaf (y=13..39, leaving 3px gap at bottom y=40..42)
        c.rect(x1, 13, x2, 39, wd[2])
        c.box(x1, 13, x2, 39, dw[1])
        c.hline(x1 + 1, x2 - 1, 13, wd[3])
        c.vline(x1 + 1, 14, 38, wd[3])
        c.vline(x2 - 1, 14, 38, dw[2])

        # Upper recessed panel (y=15..25) & lower recessed panel (y=28..37)
        c.box(x1 + 2, 15, x2 - 2, 25, dw[1])
        c.rect(x1 + 3, 16, x2 - 3, 24, dw[3])
        for vx in range(x1 + 4, x2 - 3, 2):
            c.vline(vx, 16, 24, wd[2])

        c.box(x1 + 2, 28, x2 - 2, 37, dw[1])
        c.rect(x1 + 3, 29, x2 - 3, 36, dw[3])
        for vx in range(x1 + 4, x2 - 3, 2):
            c.vline(vx, 29, 36, wd[2])

        # Bottom door shadow onto restroom floor
        c.hline(x1, x2, 40, kr[0])

        # Chrome hinges on left
        for hy in (16, 34):
            c.rect(x1, hy, x1 + 1, hy + 2, st[3])
            c.px(x1, hy, st[5])

        # Chrome occupancy slider latch on right
        lx = x2 - 3
        c.rect(lx, 25, lx + 2, 27, st[4])
        c.px(lx, 25, st[6])
        c.px(lx + 1, 26, rd[3] if occupied else bl[4])

        # Small aged white/cream enamel number plaque centered at y=16..22 (5px interior height!)
        mx = (x1 + x2) // 2
        c.rect(mx - 2, 16, mx + 2, 22, cw[4])
        c.box(mx - 2, 16, mx + 2, 22, st[2])
        if num == 1:
            c.vline(mx, 17, 21, kr[1])
            c.px(mx - 1, 18, kr[1])
            c.hline(mx - 1, mx + 1, 21, kr[1])
        elif num == 2:
            c.hline(mx - 1, mx + 1, 17, kr[1])
            c.px(mx + 1, 18, kr[1])
            c.hline(mx - 1, mx + 1, 19, kr[1])
            c.px(mx - 1, 20, kr[1])
            c.hline(mx - 1, mx + 1, 21, kr[1])

    draw_closed_stall_door(6, 20, 1, occupied=False)
    draw_closed_stall_door(23, 38, 2, occupied=True)

    # --- STALL 3 (x=41..57): HANAKO-SAN'S OMINOUSLY AJAR THIRD STALL ---
    # Pitch-dark gap on left side of stall 3 (x=41..47, y=13..42)
    c.rect(41, 13, 47, 42, kr[0])
    c.vline(41, 13, 42, ik[0])
    # Glimpse of cold white porcelain toilet rim & water glint deep in the stall shadow (NO people!)
    c.hline(43, 46, 32, cw[2])
    c.hline(42, 46, 33, cw[4])
    c.px(43, 34, cw[1])
    c.hline(43, 45, 35, tl[1])
    c.vline(44, 36, 38, cw[1])
    # Eerie faint crimson stain/smudge on the dark tile threshold of Stall 3
    c.hline(43, 46, 41, rd[0])
    c.px(44, 41, rd[2])
    c.px(45, 42, rd[1])

    # Half-peeled yellow exorcism ofuda talisman dangling from header above the ajar crack
    c.rect(45, 11, 47, 16, yl[4])
    c.px(45, 11, yl[5])
    c.px(46, 13, rd[3])
    c.px(46, 15, rd[3])

    # Ajar Stall 3 wooden door leaf swung slightly forward/outward (x=47..57, y=14..42)
    # Visible 3/4 top edge thickness of the forward-swung door leaf (y=13..14)
    c.hline(47, 57, 13, cd[3])
    c.hline(47, 57, 14, wd[4])
    # Visible left vertical thickness edge of the open door (x=47..48)
    c.rect(47, 14, 48, 41, cd[2])
    c.vline(47, 14, 41, wd[1])
    # Main ajar door face (x=49..57, y=15..41) projecting 2px lower than closed doors
    c.rect(49, 15, 57, 41, wd[2])
    c.vline(57, 14, 41, dw[1])
    c.hline(47, 57, 41, dw[0])
    c.hline(47, 58, 42, kr[0])

    # Recessed panels on the ajar door
    c.box(50, 16, 56, 26, dw[1])
    c.rect(51, 17, 55, 25, dw[2])
    c.box(50, 29, 56, 39, dw[1])
    c.rect(51, 30, 55, 38, dw[2])

    # Tarnished latch on left opening edge of ajar door (hinged on right post x=58)
    c.rect(49, 27, 50, 28, st[4])
    c.px(49, 27, rd[3])
    for hy in (17, 35):
        c.px(57, hy, st[4])
        c.px(57, hy + 1, st[2])

    # Bold crimson painted/scrawled number '3' on Stall 3 door + crimson drip!
    c.hline(52, 54, 18, rd[4])
    c.px(54, 19, rd[4])
    c.hline(52, 54, 20, rd[4])
    c.px(54, 21, rd[4])
    c.hline(52, 54, 22, rd[4])
    c.px(51, 18, rd[2])
    c.px(53, 23, rd[2])
    c.px(53, 24, rd[1])

    # Subtle grime/moisture streaks along lower woodwork
    for gx, gy in ((8, 38), (15, 37), (26, 38), (34, 38), (52, 40), (55, 39)):
        c.px(gx, gy, dw[0])

    c.save("jp-j17-hanako-stall-3")


# ---------------------------------------------------------------------------
# 2. jp-j17-anatomy-model-s (2x3 = 32x48, Class A)
# Eerie school science-room plastic medical anatomical torso display model
# standing on a dark wooden lab pedestal.
# ---------------------------------------------------------------------------
def gen_anatomy_model_s() -> None:
    c = PixelCanvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    kr = P["kuro"]
    st = P["steel"]
    kn = P["kinari"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    ak = P["aka"]
    pk = P["pink"]
    br = P["brick"]
    bl = P["blue"]
    yl = P["yellow"]

    # Ground contact shadow (bottom-right offset from top-left light)
    c.ellipse_fill(16.5, 44.5, 11.5, 2.2, kr[0])
    c.rect(6, 44, 27, 45, kr[0])

    # Class A Dark Wooden Science-Lab Display Pedestal Cabinet (x=5..26, y=29..44)
    # 6px deep 3/4 flat top plane (y=29..34)
    c.rect(5, 29, 26, 34, dw[4])
    c.box(5, 29, 26, 34, dw[1])
    c.rect(6, 30, 25, 33, wd[3])
    c.hline(6, 25, 30, wd[4])
    # Crisp 1px front top-edge highlight + 1px overhang shadow
    c.hline(6, 25, 34, wd[5])
    c.hline(5, 26, 35, dw[0])

    # Vertical front cabinet face (y=36..44)
    c.rect(5, 36, 26, 43, dw[2])
    c.vline(5, 35, 44, dw[0])
    c.vline(26, 35, 44, dw[0])
    c.box(7, 37, 24, 42, dw[1])
    c.rect(8, 38, 23, 41, dw[3])
    # Brass specimen label plaque on pedestal front
    c.rect(12, 39, 19, 40, yl[3])
    c.px(12, 39, yl[5])
    c.px(19, 40, yl[1])
    # Base plinth
    c.hline(4, 27, 43, dw[1])
    c.hline(4, 27, 44, dw[0])

    # Metal flange & chrome mounting post supporting the torso model (y=26..32)
    c.ellipse_fill(15.5, 31.8, 3.6, 1.4, st[2])
    c.hline(14, 17, 31, st[4])
    c.rect(15, 26, 16, 31, st[3])
    c.vline(15, 26, 31, st[5])

    # --- INANIMATE PLASTIC ANATOMICAL TORSO & HEAD SPECIMEN (y=3..27) ---
    # Molded plastic hip/pelvis truncation base (x=10..21, y=24..27)
    c.rect(10, 25, 21, 27, kn[2])
    c.hline(11, 20, 27, dw[1])
    c.px(10, 27, TRANSPARENT)
    c.px(21, 27, TRANSPARENT)

    # Torso outer silhouette (shoulders x=8..23 at y=14..18, waist x=10..21 at y=19..26)
    # Left half (viewer's left, x=8..15) = pale aged plastic skin + rib cutaway
    # Right half (viewer's right, x=16..23) = exposed crimson striated muscle fibers!
    c.rect(8, 15, 15, 19, kn[3])
    c.rect(16, 15, 23, 19, rd[2])
    c.rect(10, 19, 15, 26, kn[2])
    c.rect(16, 19, 21, 26, ak[2])

    # 3/4 Top shoulder planes (y=13..15) lit from top-left
    c.hline(9, 15, 14, kn[5])
    c.hline(16, 22, 14, rd[4])
    c.hline(10, 14, 13, kn[4])
    c.hline(17, 21, 13, rd[3])

    # Crisp material-colored outlines around shoulders & truncated arm stumps (NO live arms!)
    c.vline(8, 15, 19, kn[0])
    c.vline(23, 15, 19, rd[0])
    # Arm-stump cross-section ovals at shoulders (showing it's a medical torso dummy!)
    c.vline(9, 16, 19, ak[3])
    c.vline(22, 16, 19, rd[1])
    c.vline(10, 20, 26, kn[0])
    c.vline(21, 20, 26, rd[0])

    # Striated pectoral/deltoid muscle texture on right shoulder
    c.px(18, 15, rd[4])
    c.px(20, 15, ak[4])
    c.px(21, 16, cr[4])  # white tendon highlight

    # Opened Ventral Chest & Abdomen Cavity (x=11..20, y=16..25)
    c.rect(11, 16, 20, 25, dw[0])
    # Left & Right Lungs (y=16..19)
    c.rect(11, 16, 14, 19, pk[3])
    c.px(12, 16, pk[4])
    c.rect(17, 16, 20, 19, pk[2])
    c.px(18, 16, pk[3])
    # Central Heart between lungs (x=15..16, y=17..19)
    c.rect(15, 17, 16, 19, rd[3])
    c.px(15, 17, rd[4])
    # Cutaway white plastic rib bars over left lung
    c.hline(11, 13, 17, cr[5])
    c.hline(11, 13, 19, cr[4])
    # Diaphragm line (y=20)
    c.hline(11, 20, 20, rd[1])
    # Dark red-brown Liver (viewer's left = anatomical right, x=11..15, y=21..22)
    c.rect(11, 21, 15, 22, br[3])
    c.px(12, 21, br[4])
    # Pale ochre Stomach (x=16..19, y=21..22)
    c.rect(16, 21, 19, 22, cr[3])
    c.px(17, 21, cr[4])
    # Coiled Pink/Flesh Intestines in lower abdomen cavity (x=12..19, y=23..25)
    for ix in range(12, 20):
        for iy in range(23, 26):
            c.px(ix, iy, pk[3] if (ix + iy) % 2 == 0 else kn[2])
    c.hline(13, 18, 24, pk[1])

    # Anatomical Neck (x=13..18, y=11..13): exposed trachea + blue/red vessels
    c.rect(13, 11, 18, 13, ak[2])
    c.vline(13, 11, 13, kn[1])
    c.vline(15, 11, 13, cr[4])  # trachea rings
    c.px(15, 12, kn[1])
    c.vline(14, 11, 13, bl[3])  # jugular vein
    c.vline(17, 11, 13, rd[3])  # carotid artery
    c.vline(18, 11, 13, rd[0])

    # Anatomical Split Head (x=12..19, y=3..11)
    # 3/4 Top Cranium Dome (y=3..6): left pale plastic skin/skull, right red muscle!
    c.hline(13, 15, 3, kn[4])
    c.hline(16, 18, 3, rd[3])
    c.rect(12, 4, 15, 6, kn[4])
    c.rect(16, 4, 19, 6, rd[3])
    c.px(13, 4, wh[5])  # glossy plastic specular glint on skull dome
    c.px(17, 4, rd[4])
    # Face (y=7..10)
    c.rect(12, 7, 15, 10, kn[3])
    c.rect(16, 7, 19, 10, ak[3])
    c.vline(11, 5, 9, kn[0])
    c.vline(20, 5, 9, rd[0])
    # Uncanny staring medical glass eyes at y=7..8
    c.px(13, 7, wh[6])
    c.px(14, 7, kr[0])
    c.px(17, 7, kr[0])
    c.px(18, 7, wh[6])
    # Exposed nasal cartilage & white teeth grin on right muscle half (y=9..10)
    c.px(15, 8, kn[1])
    c.hline(14, 17, 10, cr[5])
    c.px(13, 10, kn[2])
    c.hline(13, 18, 11, dw[1])

    c.save("jp-j17-anatomy-model-s")


# ---------------------------------------------------------------------------
# 3. jp-j17-skeleton-stand (2x3 = 32x48, Class A)
# Dusty Japanese school biology-room anatomical bone skeleton model suspended
# on a chrome rolling lab stand.
# ---------------------------------------------------------------------------
def gen_skeleton_stand() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    ik = P["ink"]
    st = P["steel"]
    cr = P["cream"]
    wh = P["white"]
    sn = P["stone"]
    dw = P["darkwood"]
    rd = P["red"]

    # Ground contact shadow under rolling caster base
    c.ellipse_fill(16.0, 44.0, 10.5, 2.5, kr[0])

    # 3/4 Rolling Lab Stand Base (y=37..45)
    # Back two caster wheels (depth-offset higher & darker)
    for wx in (8, 23):
        c.rect(wx, 38, wx + 1, 40, st[1])
        c.px(wx, 38, st[3])
    # Elliptical heavy cast-iron/steel base hub & cross legs (y=38..42)
    c.ellipse_fill(15.5, 40.2, 7.8, 2.3, st[2])
    c.ellipse_fill(15.5, 39.6, 6.5, 1.7, st[4])
    c.hline(11, 20, 39, st[5])
    # Radial caster legs extending to 4 corners
    c.line(11, 40, 8, 38, st[3])
    c.line(20, 40, 23, 38, st[3])
    c.line(12, 41, 9, 43, st[4])
    c.line(19, 41, 22, 43, st[4])
    # Front two caster wheels (lower & brighter)
    for wx in (8, 22):
        c.rect(wx, 43, wx + 1, 45, kr[1])
        c.px(wx, 43, st[4])

    # Tall Chrome Vertical Stand Pole behind/right of skeleton (x=22..23, y=3..40)
    c.vline(22, 3, 40, st[5])
    c.vline(23, 3, 40, st[2])
    c.px(22, 18, st[6])  # height-adjustment clamp collar
    c.px(23, 18, st[3])
    # Tiny dusty red-bordered specimen label tag tied to pole (x=24..26, y=19..22)
    c.rect(24, 19, 26, 22, cr[4])
    c.hline(24, 26, 19, rd[3])
    c.px(25, 21, sn[2])

    # Top curved chrome gooseneck hanger arm (x=15..23, y=2..4)
    c.hline(16, 22, 2, st[5])
    c.hline(16, 22, 3, st[2])
    c.px(15, 3, st[4])
    c.px(15, 4, st[5])  # suspension eye-bolt hooked into top of skull

    # --- SUSPENDED ANATOMICAL BONE SKELETON SPECIMEN (x=8..21, y=5..38) ---
    # 1. Skull (x=12..18, y=5..12) with rounded 3/4 cranium dome
    c.hline(13, 17, 5, cr[5])
    c.rect(12, 6, 18, 9, cr[4])
    c.hline(13, 16, 6, wh[5])  # 3/4 top cranium highlight
    c.vline(11, 6, 9, sn[1])
    c.vline(19, 6, 9, sn[1])
    # Dark hollow eye sockets & nasal cavity
    c.rect(12, 8, 13, 9, ik[0])
    c.rect(16, 8, 17, 9, ik[0])
    c.px(14, 9, sn[3])
    c.px(15, 9, ik[0])  # nasal triangle
    # Cheekbones & jaw teeth (y=10..12)
    c.hline(12, 17, 10, cr[4])
    c.hline(13, 16, 11, wh[4])
    c.px(14, 11, sn[2])
    c.px(16, 11, sn[2])
    c.hline(13, 16, 12, sn[2])

    # 2. Cervical Spine & Clavicles (y=13..14)
    c.px(15, 13, cr[3])
    c.px(14, 13, sn[2])
    c.hline(9, 20, 14, cr[5])
    c.px(8, 14, sn[1])
    c.px(21, 14, sn[1])

    # 3. 3/4 Barrel Ribcage & Sternum (x=10..19, y=15..21)
    c.rect(11, 15, 18, 21, ik[0])  # dark hollow thoracic cavity inside ribs
    # Curved ribs wrapping around chest with sternum down x=14..15
    for ry in (15, 17, 19, 21):
        c.hline(10, 19, ry, cr[4] if ry < 21 else cr[3])
        c.px(11, ry, cr[5])
        c.px(10, ry, sn[2])
        c.px(19, ry, sn[2])
    # Intercostal side rib edges & central sternum bone
    for ry in (16, 18, 20):
        c.px(10, ry, cr[3])
        c.px(19, ry, sn[3])
    c.vline(15, 15, 19, cr[5])
    c.vline(14, 15, 19, cr[3])
    # Thoracic/Lumbar spine column visible through lower rib gap (y=20..23)
    c.vline(15, 20, 23, cr[4])
    c.vline(14, 22, 23, sn[3])
    c.px(15, 22, wh[4])

    # 4. Butterfly Pelvis Bone (x=10..19, y=24..27)
    c.hline(11, 18, 24, cr[4])
    c.rect(10, 25, 19, 26, cr[4])
    c.px(11, 24, cr[5])
    # Dark pelvic inlets / obturator foramina
    c.px(12, 25, ik[0])
    c.px(17, 25, ik[0])
    c.px(14, 26, sn[2])
    c.px(15, 26, cr[3])
    c.hline(11, 13, 27, sn[3])
    c.hline(16, 18, 27, sn[3])

    # 5. Hanging Skeletal Arms (left x=8..9, right x=20..21, y=15..28)
    # Left arm (lit side)
    c.vline(8, 15, 20, cr[4])   # humerus
    c.px(8, 21, sn[3])          # elbow joint
    c.vline(8, 22, 26, cr[4])   # radius/ulna
    c.vline(9, 23, 26, sn[2])
    c.px(8, 27, cr[5])          # bony hand & fingers
    c.px(9, 28, cr[3])
    c.px(7, 28, sn[3])
    # Right arm (shadowed near pole)
    c.vline(20, 15, 20, cr[3])
    c.px(20, 21, sn[2])
    c.vline(20, 22, 26, cr[3])
    c.px(20, 27, cr[4])
    c.px(21, 28, sn[3])

    # 6. Suspended Leg Bones & Dangling Bony Feet (y=28..38, hovering above base!)
    # Left leg (x=11..12)
    c.vline(12, 28, 32, cr[4])  # femur
    c.vline(11, 28, 31, sn[2])
    c.px(12, 32, wh[5])         # patella (kneecap)
    c.vline(12, 33, 36, cr[4])  # tibia/fibula
    c.vline(11, 33, 36, sn[3])
    c.hline(10, 12, 37, cr[5])  # tarsals/metatarsals foot projecting forward-left
    c.hline(10, 11, 38, sn[3])

    # Right leg (x=17..18)
    c.vline(17, 28, 32, cr[4])
    c.vline(18, 28, 31, sn[2])
    c.px(17, 32, wh[4])
    c.vline(17, 33, 36, cr[3])
    c.vline(18, 33, 36, sn[2])
    c.hline(17, 19, 37, cr[4])
    c.hline(18, 19, 38, sn[3])

    c.save("jp-j17-skeleton-stand")


# ---------------------------------------------------------------------------
# 4. jp-j17-music-piano-gh (4x3 = 64x48, Class A)
# Shadowy Japanese school music-room black upright piano with open ivory keys,
# dusty metronome and sheet music in moonlight. NO people.
# ---------------------------------------------------------------------------
def gen_music_piano_gh() -> None:
    c = PixelCanvas(64, 48)
    kr = P["kuro"]
    ik = P["ink"]
    kw = P["kawara"]
    tl = P["tile"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    wd = P["wood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    rd = P["red"]
    ms = P["moss"]

    # Ground contact shadow beneath upright piano & toe blocks
    c.rect(5, 43, 59, 45, kr[0])
    c.rect(7, 45, 57, 46, ik[0])

    # --- MAIN BLACK-LACQUER UPRIGHT PIANO CABINET (x=8..55, y=6..43) ---
    # 1. Class A 8px Deep 3/4 Top Lid Plane (x=8..55, y=6..13)
    c.rect(8, 6, 55, 13, kr[1])
    c.box(8, 6, 55, 13, kr[0])
    c.rect(9, 7, 54, 12, kr[2])
    # Cool blue-silver moonlight reflection bands diagonally across polished black lid
    for mx in range(11, 52):
        if 20 <= mx <= 36:
            c.px(mx, 8, kw[2])
            c.px(mx + 1, 9, kw[3])
        if 25 <= mx <= 33:
            c.px(mx, 9, kw[4])
            c.px(mx, 10, kw[2])
    # Crisp 1px front lid bevel highlight (y=13) & 1px overhang shadow (y=14)
    c.hline(9, 54, 13, kw[4])
    c.hline(16, 42, 13, kw[5])
    c.hline(8, 55, 14, kr[0])

    # 2. Upper Front Panel behind Music Desk (x=8..55, y=15..23)
    c.rect(8, 15, 55, 23, kr[1])
    c.vline(8, 15, 43, kr[0])
    c.vline(55, 15, 43, kr[0])
    # Left & Right recessed ebony molding panels with moonlight rim
    for px1, px2 in ((10, 22), (41, 53)):
        c.box(px1, 16, px2, 22, kr[0])
        c.hline(px1 + 1, px2 - 1, 16, kw[2])
        c.vline(px1 + 1, 16, 21, kw[1])
        c.rect(px1 + 2, 17, px2 - 1, 21, kr[1])
    # Brass hinge pins along upper panel
    c.px(11, 15, yl[3])
    c.px(52, 15, yl[3])

    # 3. Dusty Wooden Pyramid Metronome sitting on top-left of Piano Lid (x=13..19, y=2..10)
    # Pyramid mahogany body tapering cleanly upward (conical/pyramidal small object, NOT a cabinet!)
    c.hline(13, 19, 10, dw[0])
    c.hline(13, 19, 9, wd[2])
    c.hline(14, 18, 8, wd[3])
    c.hline(14, 18, 7, wd[3])
    c.hline(14, 18, 6, wd[4])
    c.hline(15, 17, 5, wd[4])
    c.hline(15, 17, 4, wd[5])
    c.px(16, 3, wd[5])
    c.px(16, 2, dw[1])
    # Recessed silver tempo scale plate & tilted brass pendulum rod with sliding weight!
    c.vline(16, 5, 9, cw[2])
    c.line(16, 9, 19, 4, yl[4])
    c.px(18, 5, yl[5])  # sliding brass tempo weight mid-swing!

    # Dusty small lace doily & wilted crimson rose lying on top-right of piano lid (x=43..51, y=8..11)
    c.rect(44, 9, 50, 10, cw[2])
    c.px(43, 10, cw[1])
    c.px(51, 9, cw[3])
    c.hline(45, 48, 9, ms[2])   # rose stem
    c.rect(48, 8, 50, 9, rd[3]) # wilted crimson blossom
    c.px(49, 8, rd[4])

    # 4. Open Moonlit Sheet Music resting on the Music Rack (x=25..38, y=15..22)
    c.rect(24, 22, 39, 23, kr[0])  # music ledge shadow
    c.hline(24, 39, 22, kw[2])     # music ledge lip
    # Left page (x=26..31) & Right page (x=32..37)
    c.rect(26, 15, 31, 21, cw[4])
    c.rect(32, 15, 37, 21, cw[3])
    c.vline(31, 15, 21, cw[1])     # center book spine crease
    c.hline(26, 31, 15, wh[5])
    # Tiny musical staff lines & notes
    for sy in (17, 19, 20):
        c.hline(27, 30, sy, kw[2])
        c.hline(33, 36, sy, kw[1])
    c.px(28, 17, kr[1])
    c.px(30, 19, kr[1])
    c.px(34, 17, kr[1])
    # Eerie crimson smudge/stain across right music page
    c.px(35, 18, rd[3])
    c.px(36, 19, rd[2])
    c.px(35, 19, rd[4])

    # 5. Projecting 3/4 Open Keyboard Bed & Cheek Blocks (x=6..57, y=23..31)
    # Left & Right Cheek Blocks (x=6..9 and x=54..57) with 4px 3/4 top surfaces (y=23..26)
    for cx1, cx2 in ((6, 9), (54, 57)):
        c.rect(cx1, 23, cx2, 26, kr[2])
        c.box(cx1, 23, cx2, 26, kr[0])
        c.hline(cx1 + 1, cx2 - 1, 24, kw[3])
        c.hline(cx1 + 1, cx2 - 1, 26, kw[4])  # front edge highlight of cheek block
        c.rect(cx1, 27, cx2, 31, kr[1])
        c.box(cx1, 27, cx2, 31, kr[0])

    # Open fallboard back lip (y=23..24, x=10..53)
    c.hline(10, 53, 23, kr[0])
    c.hline(10, 53, 24, kw[2])

    # Moonlit Ivory White Keys (x=10..53, y=25..29)
    c.rect(10, 25, 53, 29, wh[5])
    c.hline(10, 53, 29, cw[3])  # front key thickness
    for kx in range(10, 54):
        if (kx - 10) % 2 == 1:
            c.vline(kx, 27, 29, cw[2])
    # One ominously self-pressed shadowed key + faint red mark near middle-high octave!
    c.vline(37, 27, 29, cw[1])
    c.px(37, 28, rd[2])

    # Grouped 2-and-3 Black Ebony Sharp/Flat Keys (y=25..27) across 6 octaves
    black_key_offsets = [1, 3, 6, 8, 10]
    for oct_base in (11, 23, 35, 47):
        for bo in black_key_offsets:
            bx = oct_base + bo
            if bx <= 52:
                c.vline(bx, 25, 27, kr[0])
                c.px(bx, 25, kw[2])

    # Front keybed rail / keyslip below keys (x=6..57, y=30..31)
    c.hline(7, 56, 30, kw[3])
    c.hline(6, 57, 31, kr[0])

    # 6. Lower Piano Soundboard, Vertical Support Columns, Toe Blocks & 3 Brass Pedals (y=32..44)
    c.rect(9, 32, 54, 42, kr[1])
    c.box(12, 33, 51, 40, kr[0])
    c.rect(13, 34, 50, 39, ik[0])
    c.hline(13, 50, 34, kw[1])
    # Bottom plinth beam
    c.rect(9, 41, 54, 43, kr[2])
    c.hline(9, 54, 41, kw[2])
    c.hline(9, 54, 43, kr[0])

    # Left & Right front support columns + projecting 3/4 toe blocks (x=7..10 and x=53..56)
    for lx1, lx2 in ((7, 10), (53, 56)):
        c.rect(lx1, 32, lx2, 40, kr[2])
        c.vline(lx1, 32, 44, kr[0])
        c.vline(lx2, 32, 44, kr[0])
        c.vline(lx1 + 1, 32, 40, kw[2])
        # Projecting 3/4 toe block foot at y=40..44
        c.rect(lx1, 40, lx2, 42, kw[3])
        c.hline(lx1 + 1, lx2 - 1, 42, kw[4])
        c.rect(lx1, 43, lx2, 44, kr[1])

    # Three gleaming brass piano pedals at bottom center (x=28, 31, 34, y=41..43)
    c.rect(27, 40, 36, 43, kr[0])
    for px_ped in (28, 31, 34):
        c.vline(px_ped, 41, 42, yl[3])
        c.px(px_ped, 43, yl[5])

    c.save("jp-j17-music-piano-gh")


# ---------------------------------------------------------------------------
# 5. jp-j17-beethoven-bust-w (3x2 = 48x32, Class A)
# Dim school music-room wooden wall lined with three shadowed classical
# composer framed portraits in antique gold frames.
# ---------------------------------------------------------------------------
def gen_beethoven_bust_w() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    yl = P["yellow"]
    sw = P["straw"]
    cw = P["coolwhite"]
    wh = P["white"]
    kn = P["kinari"]
    rd = P["red"]

    # Ground contact shadow along base of music-room gallery wall section
    c.rect(3, 28, 45, 30, kr[0])

    # Class A 5px Deep 3/4 Timber Wall Top Cornice Plane (x=2..45, y=2..6)
    c.rect(2, 2, 45, 6, dw[3])
    c.box(2, 2, 45, 6, dw[0])
    c.rect(3, 3, 44, 5, wd[2])
    c.hline(3, 44, 3, wd[3])
    # Wood plank joints across top plane
    for jx in (12, 24, 36):
        c.vline(jx, 3, 5, dw[2])
    # Crisp 1px front cornice highlight (y=7) & 1px deep overhang shadow (y=8)
    c.hline(2, 45, 7, cd[3])
    c.px(2, 7, dw[0])
    c.px(45, 7, dw[0])
    c.hline(2, 45, 8, dw[0])

    # Vertical Dark Timber Music-Room Wall Face (x=2..45, y=9..28)
    c.rect(2, 9, 45, 25, dw[2])
    c.vline(2, 8, 28, dw[0])
    c.vline(45, 8, 28, dw[0])
    # Vertical tongue-and-groove timber wall seams
    for wx in range(5, 45, 4):
        c.vline(wx, 9, 24, dw[1])
        if wx + 1 < 45:
            c.vline(wx + 1, 9, 24, dw[3])

    # Lower wainscot chair-rail & projecting base plinth (y=25..28)
    c.hline(3, 44, 25, wd[3])
    c.rect(3, 26, 44, 27, dw[1])
    c.hline(2, 45, 28, dw[0])

    # Helper for antique gold picture frame
    def draw_gold_frame(x1: int, y1: int, x2: int, y2: int) -> None:
        # Drop shadow on wooden wall right & bottom of frame
        c.vline(x2 + 1, y1 + 1, y2 + 1, dw[0])
        c.hline(x1 + 1, x2 + 1, y2 + 1, dw[0])
        # Tarnished antique gold outer frame
        c.rect(x1, y1, x2, y2, yl[2])
        c.hline(x1, x2, y1, yl[4])
        c.vline(x1, y1, y2, yl[3])
        c.hline(x1, x2, y2, yl[1])
        c.vline(x2, y1, y2, yl[1])
        # Corner gold filigree glints
        c.px(x1, y1, yl[5])
        c.px(x2, y1, yl[3])
        c.px(x1, y2, yl[3])
        # Dark canvas background inside frame
        c.rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, kr[0])
        c.hline(x1 + 1, x2 - 1, y1 + 1, ik[1])

    # Portrait 1 (Left, x=5..15, y=10..23): Powdered-Wig Baroque Composer (Bach / Handel)
    draw_gold_frame(5, 10, 15, 23)
    # Powdered curled white wig
    c.hline(9, 11, 12, cw[4])
    c.rect(8, 13, 12, 16, cw[3])
    c.vline(8, 14, 17, cw[4])
    c.vline(12, 14, 17, cw[2])
    # Shadowed sepia portrait face
    c.rect(9, 14, 11, 17, kn[2])
    c.px(9, 15, kr[0])
    c.px(11, 15, kr[0])
    # Dark velvet coat & white lace jabot
    c.rect(7, 18, 13, 22, kr[1])
    c.vline(10, 18, 21, wh[4])
    c.px(9, 19, cw[2])

    # Portrait 2 (Center focal, x=18..29, y=9..23): BEETHOVEN — Wild Silver Hair & Eerie Red Eyes!
    draw_gold_frame(18, 9, 29, 23)
    # Wild windswept silver-grey Beethoven hair halo (x=20..27, y=11..16)
    c.hline(21, 26, 11, kw_h := P["kawara"][5])
    c.rect(20, 12, 27, 16, P["kawara"][3])
    c.px(19, 13, P["kawara"][2])
    c.px(28, 14, P["kawara"][2])
    c.px(21, 12, cw[4])
    c.px(25, 12, kw_h)
    # Scowling face (x=22..25, y=13..17)
    c.rect(22, 13, 25, 17, kn[2])
    c.hline(22, 25, 13, kn[3])
    # Uncanny glowing crimson eyes beneath furrowed brow!
    c.hline(21, 26, 14, kr[0])
    c.px(22, 14, rd[4])
    c.px(25, 14, rd[4])
    # Dark tear-like streak & stern mouth
    c.px(22, 15, rd[1])
    c.hline(23, 24, 16, dw[1])
    # Dark frock coat & knotted white cravat scarf (y=18..22)
    c.rect(20, 18, 27, 22, ik[1])
    c.hline(21, 26, 18, kr[2])
    c.rect(23, 18, 24, 20, wh[5])
    c.px(22, 19, rd[2])  # Beethoven's iconic red scarf fold

    # Portrait 3 (Right, x=32..42, y=10..23): Shadowed Romantic Composer (Schubert) + cobweb
    draw_gold_frame(32, 10, 42, 23)
    # Dark curly hair & shadowed pale face with tiny round spectacle glints
    c.hline(35, 39, 12, dw[1])
    c.rect(35, 13, 39, 15, dw[2])
    c.rect(36, 14, 38, 17, kn[1])
    c.px(36, 15, cw[4])  # eerie spectacle glint 1
    c.px(38, 15, cw[4])  # eerie spectacle glint 2
    c.rect(34, 18, 40, 22, kr[1])
    c.vline(37, 18, 21, cw[3])
    # Dusty silver cobweb stretched across top-right corner of wall & frame
    c.line(41, 9, 44, 12, sw[3] if False else cw[2])
    c.px(43, 9, cw[3])
    c.px(44, 10, cw[2])
    c.px(42, 10, cw[1])

    # Tiny brass nameplates centered under each portrait on the frame bottom rail
    for nx in (9, 23, 36):
        c.hline(nx, nx + 1, 23, sw[5])

    c.save("jp-j17-beethoven-bust-w")


# ---------------------------------------------------------------------------
# 6. jp-j17-cursed-chalkbd (4x2 = 64x32, Class A)
# Dark abandoned classroom green chalkboard covered in frantic white-and-red
# chalk tally marks and eerie warnings.
# ---------------------------------------------------------------------------
def gen_cursed_chalkbd() -> None:
    c = PixelCanvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    md = P["midori"]
    fl = P["foliage"]
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    ak = P["aka"]
    og = P["orange"]

    # Wall/floor shadow below projecting chalk tray
    c.rect(3, 28, 61, 30, kr[0])

    # Class A 5px Deep 3/4 Timber Chalkboard Header Housing & Top Shelf (x=2..61, y=2..6)
    c.rect(2, 2, 61, 6, dw[3])
    c.box(2, 2, 61, 6, dw[0])
    c.rect(3, 3, 60, 5, wd[3])
    c.hline(3, 60, 3, wd[4])
    # Small vintage gray classroom PA speaker box mounted at top-center of header (x=28..35, y=2..6)
    c.rect(28, 2, 35, 5, st[3])
    c.box(28, 2, 35, 5, st[0])
    c.hline(29, 34, 3, st[5])
    c.px(30, 4, st[1])
    c.px(32, 4, st[1])
    c.px(33, 4, st[1])

    # Crisp 1px front timber header lip (y=7) & 1px overhang shadow onto board (y=8)
    c.hline(2, 61, 7, cd[4])
    c.px(2, 7, dw[0])
    c.px(61, 7, dw[0])
    c.hline(2, 61, 8, dw[0])

    # Outer wooden side frames of chalkboard (x=2..4 and x=59..61, y=8..25)
    for fx1, fx2 in ((2, 4), (59, 61)):
        c.rect(fx1, 8, fx2, 25, wd[2])
        c.vline(fx1, 8, 27, dw[0])
        c.vline(fx2, 8, 27, dw[1])
        c.vline(fx1 + 1, 9, 24, wd[3])

    # Dark Slate-Green Classroom Chalkboard Surface (x=5..58, y=9..24)
    c.rect(5, 9, 58, 24, md[1])
    c.hline(5, 58, 9, md[0])
    c.vline(5, 9, 24, md[0])
    # Ghostly dusty chalk-erased cloudy smudges across the green slate
    for sx, sy, sw_w, sh_h in ((9, 11, 10, 6), (25, 12, 15, 8), (43, 10, 12, 9)):
        for yy in range(sy, sy + sh_h):
            for xx in range(sx, sx + sw_w):
                if (xx + yy) % 2 == 0:
                    c.px(xx, yy, md[2])
    for gx, gy in ((7, 22), (18, 23), (38, 22), (55, 23)):
        c.px(gx, gy, fl[0])

    # --- FRANTIC WHITE & RED CHALK TALLY MARKS & EERIE WARNINGS ---
    # 1. Left section (x=7..22): Frantic white 5-bar tallies & Japanese 正 tallies
    def draw_tally_5(tx: int, ty: int, col: RGBA, slash_col: RGBA) -> None:
        for i in range(4):
            c.vline(tx + i * 2, ty, ty + 3, col)
        c.line(tx - 1, ty + 3, tx + 7, ty, slash_col)

    draw_tally_5(8, 11, wh[5], wh[4])
    draw_tally_5(8, 17, cw[4], wh[5])
    # Japanese 正 (5-stroke) chalk tallies at x=17..21
    c.hline(17, 21, 11, wh[5])
    c.vline(19, 11, 15, wh[5])
    c.hline(19, 21, 13, cw[4])
    c.vline(17, 13, 15, cw[4])
    c.hline(17, 21, 15, wh[5])

    c.hline(17, 21, 18, rd[4])
    c.vline(19, 18, 22, rd[4])
    c.hline(19, 21, 20, rd[3])
    c.vline(17, 20, 22, rd[3])
    c.hline(17, 21, 22, rd[4])

    # 2. Center section (x=24..42): Bold crimson-red chalk warning glyphs & frantic circle/eye!
    # Large jagged red chalk warning kanji-like glyphs ("逃" / "見" / "四")
    # Glyph 1 (x=25..30, y=11..19)
    c.box(26, 11, 29, 15, rd[4])
    c.hline(26, 29, 13, rd[3])
    c.px(26, 17, rd[4])
    c.px(25, 18, rd[3])
    c.vline(29, 16, 18, rd[4])
    c.hline(29, 31, 18, rd[5])
    # Vertical dripping red chalk/streak
    c.vline(28, 19, 22, rd[2])

    # Glyph 2 / Frantic Watching Eye & Cross-out scratch (x=33..41, y=11..21)
    c.hline(35, 39, 12, rd[4])
    c.hline(35, 39, 16, rd[4])
    c.px(34, 13, rd[3])
    c.px(34, 15, rd[3])
    c.px(40, 13, rd[3])
    c.px(40, 15, rd[3])
    c.rect(36, 13, 38, 15, wh[5])
    c.px(37, 14, rd[4])  # eerie red pupil inside chalk eye
    # Frantic white & red X-slash below
    c.line(33, 18, 41, 22, rd[4])
    c.line(33, 22, 41, 18, rd[3])
    c.px(24, 21, wh[4])
    c.hline(26, 31, 21, cw[3])

    # 3. Right section (x=44..57): Dense overlapping white & red tally marks + spiral scratch
    draw_tally_5(44, 11, cw[5], rd[4])
    draw_tally_5(45, 18, wh[4], cw[4])
    # Frantic vertical scratch bars crowding the right edge
    for sx in (53, 55, 57):
        c.vline(sx, 10, 15, wh[5] if sx != 55 else rd[4])
    for sx in (54, 56, 57):
        c.vline(sx, 17, 22, rd[3] if sx == 56 else cw[4])

    # Projecting 3/4 Bottom Chalk Tray Ledge (x=2..61, y=25..28)
    c.hline(3, 60, 25, st[4])  # top metallic/wood chalk trough
    c.hline(3, 60, 26, wd[4])  # front lip highlight
    c.hline(2, 61, 27, dw[1])  # front tray fascia
    c.hline(2, 61, 28, dw[0])

    # Broken white & red chalk sticks lying in the tray + classic orange Kokuban-keshi eraser!
    c.hline(12, 15, 25, wh[6])
    c.hline(21, 23, 25, rd[4])
    c.hline(35, 37, 25, wh[5])
    # Japanese corduroy chalkboard eraser (orange top handle + dark felt pad, x=46..51, y=23..25)
    c.rect(46, 23, 51, 24, og[4])
    c.hline(46, 51, 23, og[5])
    c.hline(46, 51, 25, kr[1])
    c.px(52, 25, cw[3])  # puff of chalk dust beside eraser

    c.save("jp-j17-cursed-chalkbd")


# ---------------------------------------------------------------------------
# 7. jp-j17-mirror-hall-crk (3x3 = 48x48, Class A)
# Tall wooden-framed school corridor full-length mirror spiderweb-cracked
# and reflecting faint violet candlelight.
# ---------------------------------------------------------------------------
def gen_mirror_hall_crk() -> None:
    c = PixelCanvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    gl = P["glass"]
    nv = P["navy"]
    cw = P["coolwhite"]
    wh = P["white"]
    pk = P["pink"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]

    # Ground contact shadow beneath corridor mirror pedestal
    c.rect(8, 44, 41, 46, kr[0])
    c.hline(10, 39, 46, ik[0])

    # Class A 6px Deep 3/4 Wooden Crown Pediment Top Plane (x=9..38, y=2..7)
    c.rect(9, 2, 38, 7, dw[3])
    c.box(9, 2, 38, 7, dw[0])
    c.rect(10, 3, 37, 6, wd[2])
    c.hline(10, 37, 3, wd[3])
    # Crisp 1px front cornice highlight (y=7) & 1px overhang shadow (y=8)
    c.hline(10, 37, 7, cd[3])
    c.hline(9, 38, 8, dw[0])

    # Sturdy Vertical Dark-Wood Mirror Side Frame Pillars (x=10..13 and x=34..37, y=8..39)
    for fx1, fx2 in ((10, 13), (34, 37)):
        c.rect(fx1, 8, fx2, 39, dw[2])
        c.vline(fx1, 8, 39, dw[0])
        c.vline(fx2, 8, 39, dw[0])
        c.vline(fx1 + 1, 9, 38, wd[3])
        c.vline(fx1 + 2, 9, 38, wd[1])

    # Deep Midnight Corridor Full-Length Mirror Glass (x=14..33, y=9..38)
    c.rect(14, 9, 33, 38, gl[0])
    # Subtle reflected dark corridor wall & window moonlight depth bands inside glass
    c.rect(15, 10, 32, 37, nv[0])
    c.rect(20, 10, 29, 26, nv[1])
    c.vline(14, 9, 38, ik[0])
    c.hline(14, 33, 9, ik[0])
    # Cool diagonal corridor sheen in upper glass
    c.line(15, 15, 22, 10, gl[2])
    c.line(15, 16, 23, 10, gl[1])

    # --- FAINT VIOLET CANDLELIGHT REFLECTION IN LOWER-LEFT MIRROR (NO PEOPLE!) ---
    # Soft violet-magenta atmospheric glow aura inside the dark glass (around x=19, y=31)
    c.ellipse_fill(19.0, 31.0, 4.8, 4.5, ik[2])
    c.ellipse_fill(19.0, 31.0, 3.3, 3.2, pk[0])
    c.ellipse_fill(19.0, 30.5, 2.0, 2.2, pk[2])
    # Tiny reflected pale wax candle stem & flickering violet-gold flame point
    c.vline(19, 32, 35, pk[3])
    c.vline(18, 33, 35, pk[1])
    c.px(19, 31, og[4])
    c.px(19, 30, yl[5])
    c.px(19, 29, pk[4])

    # --- DRAMATIC SPIDERWEB CRACK RADIATING FROM (26, 19) ---
    hx, hy = 26, 19
    # Razor-crisp radial fracture lines across the dark glass
    radials = [
        (15, 11, cw[3]),
        (24, 10, gl[5]),
        (32, 13, cw[3]),
        (32, 25, gl[5]),
        (29, 35, cw[3]),
        (17, 33, gl[4]),
        (15, 20, cw[3]),
    ]
    for rx, ry, rcol in radials:
        c.line(hx, hy, rx, ry, rcol)
    # Two delicate spiderweb crack rings connecting the radials
    for x1, y1, x2, y2, wcol in (
        (23, 16, 25, 14, gl[5]),
        (25, 14, 29, 16, cw[3]),
        (29, 16, 29, 22, gl[4]),
        (29, 22, 27, 25, cw[3]),
        (27, 25, 22, 23, gl[4]),
        (22, 23, 21, 19, gl[5]),
        (19, 14, 24, 12, gl[3]),
        (31, 15, 31, 23, gl[3]),
    ):
        c.line(x1, y1, x2, y2, wcol)
    # Impact focal point highlight + dark missing-shard pit
    c.px(hx, hy, gl[0])
    c.px(hx - 1, hy, wh[5])
    c.px(hx, hy - 1, cw[5])
    c.px(hx + 1, hy + 1, cw[4])

    # Small yellow sealing talisman (ofuda) stuck over right frame pillar & glass edge (x=32..36, y=15..20)
    c.rect(33, 15, 35, 20, yl[4])
    c.px(33, 15, yl[5])
    c.px(34, 17, rd[3])
    c.px(34, 19, rd[3])

    # Class A Projecting 3/4 Wooden Base Pedestal & Step Ledge (x=8..39, y=39..44)
    # 3px deep top wooden ledge in front of mirror glass (y=39..41)
    c.rect(8, 39, 39, 41, dw[4])
    c.hline(8, 39, 39, wd[3])
    c.hline(9, 38, 41, cd[3])
    # Tiny fallen glass shards glinting on the dark wooden pedestal ledge!
    c.px(24, 40, cw[5])
    c.px(27, 40, gl[5])
    c.px(29, 39, cw[4])
    # Vertical plinth front (y=42..44)
    c.rect(8, 42, 39, 44, dw[2])
    c.box(8, 39, 39, 44, dw[0])
    c.hline(9, 38, 43, dw[3])

    c.save("jp-j17-mirror-hall-crk")


# ---------------------------------------------------------------------------
# 8. jp-j17-locked-inciner (3x3 = 48x48, Class A)
# Soot-stained old Japanese schoolyard brick trash incinerator with rusted
# iron hatch glowing faintly amber inside.
# ---------------------------------------------------------------------------
def gen_locked_inciner() -> None:
    c = PixelCanvas(48, 48)
    br = P["brick"]
    ch = P["cha"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    sn = P["stone"]
    cn = P["concrete"]
    ms = P["moss"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]

    # Ground contact shadow around concrete pad
    c.rect(7, 44, 42, 46, kr[0])

    # Weathered Concrete Base Pad (x=7..40, y=40..44)
    c.rect(7, 40, 40, 44, cn[2])
    c.box(7, 40, 40, 44, kr[0])
    c.hline(8, 39, 41, cn[3])
    c.rect(8, 42, 39, 43, cn[1])
    # Soot & grey ash pile smudge in front of firebox on concrete pad
    c.hline(17, 30, 41, kr[2])
    c.hline(19, 28, 42, kr[1])

    # --- CLASS A BRICK FURNACE BODY (x=9..38, y=13..41) ---
    # 1. 6px Deep 3/4 Weathered Concrete & Soot-Stained Top Cap Slab (x=9..38, y=13..18)
    c.rect(9, 13, 38, 18, sn[2])
    c.box(9, 13, 38, 18, kr[0])
    c.rect(10, 14, 37, 17, sn[3])
    # Soot darkening around chimney collar & top-left highlight
    c.hline(10, 36, 14, sn[4])
    c.ellipse_fill(23.5, 15.2, 6.8, 2.0, kr[2])
    # Crisp 1px front concrete slab rim (y=18) & 1px overhang shadow (y=19)
    c.hline(10, 37, 18, sn[5])
    c.hline(20, 28, 18, sn[3])  # soot-dulled center
    c.hline(9, 38, 19, kr[0])

    # 2. Rusted Iron Smokestack Chimney + Wire Spark-Arrestor Cap (x=19..28, y=2..15)
    # Bolted iron base flange on top slab (y=14..16)
    c.ellipse_fill(23.5, 15.0, 5.2, 1.8, st[1])
    c.hline(20, 27, 15, st[3])
    # Cylindrical rusted iron chimney stack (x=20..27, y=5..15)
    for cx_col, c_tone in ((20, st[1]), (21, st[3]), (22, ch[2]), (23, st[2]), (24, kr[2]), (25, ch[1]), (26, st[1]), (27, kr[0])):
        c.vline(cx_col, 5, 14, c_tone)
    c.hline(20, 27, 10, st[0])  # horizontal iron pipe joint ring
    c.hline(21, 25, 11, st[3])
    # 3/4 Elliptical Chimney Mouth & Rusted Wire Mesh Spark-Arrestor Cage (y=2..6)
    c.ellipse_fill(23.5, 5.0, 4.2, 1.6, kr[0])
    c.hline(20, 27, 6, st[3])
    c.px(19, 5, st[2])
    c.px(28, 5, st[1])
    # Wire mesh cage dome (y=2..4)
    c.hline(21, 26, 2, st[2])
    c.vline(21, 3, 4, st[3])
    c.vline(23, 2, 4, ch[2])
    c.vline(25, 2, 4, st[2])
    c.vline(26, 3, 4, st[1])

    # 3. Front Staggered Red-Brown Brick Masonry Wall (x=9..38, y=20..41)
    c.rect(9, 20, 38, 41, br[2])
    c.vline(9, 19, 41, dw[0])
    c.vline(38, 19, 41, dw[0])
    c.hline(9, 38, 41, dw[0])

    # Brick mortar courses (3px brick height) + staggered vertical mortar joints
    for row_idx, by in enumerate(range(20, 41, 3)):
        c.hline(10, 37, by, dw[1])
        offset = 0 if row_idx % 2 == 0 else 3
        for bx in range(10, 38):
            if (bx - 10 + offset) % 6 == 0 and by + 2 <= 40:
                c.vline(bx, by + 1, by + 2, dw[1])
            elif by + 1 <= 40:
                # Subtle brick variation
                tone = br[3] if (bx + row_idx) % 5 == 0 else (ch[2] if (bx + row_idx) % 7 == 0 else br[2])
                c.px(bx, by + 1, tone)
                if by + 2 <= 40:
                    c.px(bx, by + 2, br[1] if (bx + row_idx) % 4 == 0 else tone)

    # Damp green moss creeping up lower left/right brick corners
    for mx_p, my_p, mc in (
        (10, 39, ms[1]), (11, 40, ms[2]), (10, 40, ms[0]), (12, 40, ms[1]),
        (36, 40, ms[1]), (37, 39, ms[0]), (37, 40, ms[2]),
    ):
        c.px(mx_p, my_p, mc)

    # Heavy Black Soot Plume blackened directly above the iron firebox hatch (x=16..31, y=20..25)
    for sy in range(20, 26):
        half = 8 - (25 - sy)
        for sx in range(24 - half, 24 + half):
            c.px(sx, sy, kr[0] if abs(sx - 24) < half - 2 else kr[1])

    # 4. Rusted Cast-Iron Firebox Hatch Door Glowing Faintly Amber Inside (x=15..32, y=25..39)
    # Heavy outer iron frame
    c.rect(15, 25, 32, 39, st[0])
    c.box(16, 26, 31, 38, st[2])
    c.rect(17, 27, 30, 37, kr[1])
    # Rust patches on iron door
    for rx, ry in ((18, 28), (19, 27), (28, 28), (27, 35), (18, 36), (22, 34)):
        c.px(rx, ry, ch[2])
    # Iron hinges on left
    for hy in (28, 35):
        c.rect(15, hy, 16, hy + 1, st[3])

    # Eerie Smoldering Amber-Orange Glow visible through upper draft slots & warped bottom seam!
    for vx in (19, 22, 25, 28):
        c.vline(vx, 29, 30, og[3])
        c.px(vx, 29, yl[4])
        c.px(vx, 31, rd[2])
    # Warped glowing bottom crack of hatch (x=18..29, y=37..38)
    c.hline(18, 29, 37, og[4])
    c.hline(20, 26, 37, yl[4])
    c.hline(19, 28, 38, rd[3])
    # Faint warm amber reflection on brick ash-lip directly below hatch (y=39..40)
    c.hline(20, 27, 39, og[2])
    c.hline(22, 25, 39, og[3])

    # Heavy horizontal iron locking bar (y=32..33) + chained brass/iron padlock on right!
    c.hline(16, 32, 32, st[4])
    c.hline(16, 32, 33, st[1])
    # Padlock (x=29..31, y=33..36)
    c.px(30, 33, st[5])  # shackle
    c.rect(29, 34, 31, 36, yl[2])
    c.px(29, 34, yl[4])
    c.px(30, 35, dw[0])  # keyhole

    c.save("jp-j17-locked-inciner")


# ---------------------------------------------------------------------------
# 9. jp-j17-red-crayon-dsk (3x2 = 48x32, Class B)
# Lone scratched wooden school desk bearing a glass vase with a wilted white
# flower, red chalk scribbles and yellow talisman.
# ---------------------------------------------------------------------------
def gen_red_crayon_dsk() -> None:
    c = PixelCanvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    ms = P["moss"]
    rd = P["red"]
    ak = P["aka"]
    yl = P["yellow"]

    # Ground contact shadow connecting the 4 tubular steel desk legs in 3/4
    c.rect(9, 26, 39, 28, kr[0])
    c.hline(11, 38, 29, kr[0])

    # Tubular Steel Legs in True 3/4 Depth Offset:
    # Back two legs (higher y=20..25, darker steel)
    for bx in (11, 35):
        c.vline(bx, 20, 25, st[2])
        c.vline(bx + 1, 20, 25, st[0])
    # Side horizontal tubular foot/frame braces connecting front & back legs
    c.line(9, 25, 11, 23, st[2])
    c.line(38, 25, 36, 23, st[2])

    # Front two tubular steel legs (lower y=17..28, brighter steel + dark rubber feet)
    for fx in (9, 37):
        c.vline(fx, 17, 27, st[4])
        c.vline(fx + 1, 17, 27, st[1])
        c.hline(fx, fx + 1, 28, kr[1])  # rubber floor glide cap
    # Bag hook welded on right steel frame
    c.px(39, 19, st[3])
    c.px(39, 20, st[2])

    # Under-Desk Open Metal Book-Box Shelf (JIS Japanese school desk style, x=10..37, y=17..21)
    c.rect(10, 17, 37, 21, st[2])
    c.hline(10, 37, 21, st[0])
    # Recessed dark book-cubby opening (x=12..35, y=18..20)
    c.rect(12, 18, 35, 20, kr[0])
    # Forgotten pale corner of a textbook/notebook tucked deep inside cubby
    c.hline(27, 33, 19, cw[3])
    c.hline(28, 32, 20, cw[1])

    # --- CLASS B 10px DEEP 3/4 WOODEN DESKTOP PLANE (x=7..40, y=7..16) ---
    c.rect(7, 7, 40, 15, cd[3])
    c.box(7, 7, 40, 15, dw[1])
    c.hline(8, 39, 8, cd[4])
    # Subtle horizontal wood grain streaks
    for gy, gx1, gx2, gt in (
        (9, 9, 22, cd[4]),
        (11, 12, 36, wd[4]),
        (13, 8, 25, wd[3]),
        (14, 20, 38, cd[2]),
    ):
        c.hline(gx1, gx2, gy, gt)

    # Crisp 1px front plywood desktop bevel edge (y=16) + 1px shadow (y=17)
    c.hline(8, 39, 16, cd[5])
    c.px(7, 16, dw[1])
    c.px(40, 16, dw[1])
    c.hline(10, 37, 17, dw[0])

    # Deep compass/knife gouge scratches + frantic red chalk/crayon scribbles on desktop!
    # Knife gouges
    c.line(10, 9, 14, 11, dw[1])
    c.line(18, 13, 22, 13, dw[2])
    # Red crayon/chalk scribbles ("死" / jagged X-marks / frantic red strokes)
    c.line(10, 11, 14, 14, rd[3])
    c.line(14, 11, 10, 14, rd[4])
    c.hline(16, 20, 9, rd[3])
    c.vline(18, 9, 12, rd[4])
    c.px(17, 11, ak[4])
    c.px(20, 11, rd[3])
    c.hline(20, 22, 14, rd[3])
    c.px(35, 10, rd[3])
    c.px(36, 11, rd[2])

    # Yellow Exorcism/Ward Ofuda Talisman pasted over front-left edge & hanging down (x=13..16, y=13..20)
    c.rect(13, 13, 16, 20, yl[4])
    c.hline(13, 16, 13, yl[5])
    c.vline(16, 14, 20, yl[2])
    # Vermilion brush seal marks down center of talisman
    for ty in (14, 16, 18, 19):
        c.px(14, ty, rd[3])
    c.px(15, 15, rd[2])

    # Clear Blue-Tinted Glass Vase + Drooping Wilted White Memorial Flower (x=25..35, y=3..13)
    # Shadow of vase on desktop
    c.hline(26, 30, 13, wd[2])
    # Translucent glass bottle/vase (x=25..28, y=7..12)
    c.rect(25, 9, 28, 12, gl[3])
    c.vline(25, 9, 12, gl[5])   # specular glass highlight
    c.vline(28, 9, 12, gl[1])
    c.hline(26, 27, 7, gl[5])   # narrow vase lip
    c.hline(26, 27, 8, gl[3])
    c.hline(25, 28, 11, gl[4])  # water line inside vase

    # Bent green flower stem arching up then drooping down to the right
    c.vline(27, 4, 7, ms[2])
    c.px(28, 3, ms[3])
    c.px(29, 3, ms[3])
    c.px(30, 4, ms[2])
    # Drooping wilted white chrysanthemum/lily blossom head (x=30..34, y=4..8)
    c.rect(31, 4, 33, 6, wh[5])
    c.px(30, 5, cw[4])
    c.px(34, 5, cr[4])
    c.px(31, 7, wh[4])
    c.px(33, 7, cr[3])
    c.px(32, 8, cw[3])
    # Two fallen wilted white petals resting on the scratched desktop below
    c.px(31, 12, wh[5])
    c.px(32, 12, cr[4])
    c.px(23, 12, wh[4])

    c.save("jp-j17-red-crayon-dsk")


# ---------------------------------------------------------------------------
# 10. jp-j17-chalk-outline-dc (3x2 = 48x32, Class C)
# Walkable ground decal of eerie white chalk ward markings and scattered
# torn paper talismans on dark floor.
# ---------------------------------------------------------------------------
def gen_chalk_outline_dc() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]
    ik = P["ink"]

    # Low-contrast Dark Aged Classroom Wooden Floorboard Patch (walkable Class C decal, y=4..27)
    # Tapered ragged plank ends on left/right so it blends naturally onto dark indoor floors
    plank_spans = [
        (4, 7, 7, 41),
        (8, 11, 4, 43),
        (12, 15, 3, 44),
        (16, 19, 4, 44),
        (20, 23, 5, 42),
        (24, 27, 8, 40),
    ]
    for idx, (y1, y2, x1, x2) in enumerate(plank_spans):
        base_tone = dw[2] if idx % 2 == 0 else dw[3]
        c.rect(x1, y1, x2, y2, base_tone)
        # Subtle dark seam between horizontal floorboards
        c.hline(x1, x2, y2, dw[1])
        # Subtle wood grain & staggered vertical board-end joints
        for gx in range(x1 + 2, x2 - 2, 5):
            c.px(gx, y1 + 1, dw[3] if base_tone == dw[2] else wd[2])
        joint_x = 16 + (idx * 9) % 20
        if x1 + 3 < joint_x < x2 - 3:
            c.vline(joint_x, y1, y2, dw[1])
        # Outer dark edge feathering (binary alpha, dark ramp tones)
        c.px(x1, y1, dw[1])
        c.px(x2, y1, dw[1])

    # --- 3/4 FORESHORTENED WHITE CHALK WARD BARRIER & SEAL GLYPHS ---
    cx, cy = 23.5, 15.5
    rx_o, ry_o = 14.5, 8.2
    rx_i, ry_i = 10.2, 5.6

    # Draw powdery double foreshortened chalk ellipses (broken naturally across plank seams y%4==3)
    for y in range(5, 27):
        for x in range(6, 42):
            if c.get(x, y)[3] == 0:
                continue
            do = math.sqrt(((x - cx) / rx_o) ** 2 + ((y - cy) / ry_o) ** 2)
            di = math.sqrt(((x - cx) / rx_i) ** 2 + ((y - cy) / ry_i) ** 2)
            on_seam = (y % 4 == 3)
            if 0.93 <= do <= 1.06:
                c.px(x, y, cw[2] if on_seam else (wh[5] if (x + y) % 2 == 0 else cw[4]))
            elif 0.91 <= di <= 1.07:
                c.px(x, y, cw[1] if on_seam else cw[3])

    # Inner foreshortened 3/4 diamond/star ward lines & central binding glyph
    pts = [(24, 10), (33, 15), (24, 21), (14, 15)]
    for i in range(4):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % 4]
        c.line(x1, y1, x2, y2, cw[3])
    c.line(17, 12, 30, 19, cw[2])
    c.line(17, 19, 30, 12, cw[2])

    # Central chalk ward character + 4 cardinal chalk rune ticks outside outer ring
    c.hline(22, 25, 15, wh[5])
    c.vline(24, 14, 17, wh[5])
    c.px(23, 16, cw[4])
    # Cardinal chalk ticks (N, S, W, E)
    for tx, ty in ((23, 6), (24, 6), (23, 25), (24, 25), (7, 15), (8, 15), (39, 15), (40, 15)):
        c.px(tx, ty, cw[4])

    # --- SCATTERED TORN PAPER TALISMANS (OFUDA) LYING ON THE DARK FLOOR ---
    def draw_floor_talisman(tx: int, ty: int, horizontal: bool, yellow_paper: bool, torn: bool) -> None:
        p_hi = yl[5] if yellow_paper else cr[5]
        p_md = yl[4] if yellow_paper else cr[4]
        p_lo = yl[2] if yellow_paper else cr[2]
        if horizontal:
            c.rect(tx, ty, tx + 4, ty + 2, p_md)
            c.hline(tx, tx + 3, ty, p_hi)
            c.hline(tx, tx + 4, ty + 2, dw[0])  # thin contact shadow edge
            c.px(tx + 1, ty + 1, rd[3])
            c.px(tx + 3, ty + 1, rd[3])
            if torn:
                c.px(tx + 4, ty, dw[2])  # jagged torn corner
                c.px(tx + 2, ty + 1, p_lo)
        else:
            c.rect(tx, ty, tx + 2, ty + 4, p_md)
            c.vline(tx, ty, ty + 3, p_hi)
            c.vline(tx + 2, ty + 1, ty + 4, p_lo)
            c.px(tx + 1, ty + 1, rd[3])
            c.px(tx + 1, ty + 3, rd[3])
            if torn:
                c.px(tx + 2, ty, dw[2])

    # 1. Yellow torn talisman overlapping upper-left chalk ring
    draw_floor_talisman(11, 9, horizontal=True, yellow_paper=True, torn=True)
    # 2. White/cream exorcism slip near top-right
    draw_floor_talisman(31, 8, horizontal=False, yellow_paper=False, torn=False)
    # 3. Torn-in-half yellow talisman pair near lower-right!
    c.rect(31, 20, 33, 22, yl[4])
    c.px(31, 20, yl[5])
    c.px(32, 21, rd[3])
    c.rect(35, 21, 37, 23, yl[3])  # severed second half nearby!
    c.px(36, 22, rd[3])
    # 4. Yellow talisman at lower-left across chalk line
    draw_floor_talisman(13, 21, horizontal=True, yellow_paper=True, torn=False)
    # 5. Smudged ash/char mark beside torn center-right slip
    c.px(34, 21, ik[0])
    c.px(34, 22, dw[0])

    c.save("jp-j17-chalk-outline-dc")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-hanako-stall-3", 4, 3, "A"),
    ("jp-j17-anatomy-model-s", 2, 3, "A"),
    ("jp-j17-skeleton-stand", 2, 3, "A"),
    ("jp-j17-music-piano-gh", 4, 3, "A"),
    ("jp-j17-beethoven-bust-w", 3, 2, "A"),
    ("jp-j17-cursed-chalkbd", 4, 2, "A"),
    ("jp-j17-mirror-hall-crk", 3, 3, "A"),
    ("jp-j17-locked-inciner", 3, 3, "A"),
    ("jp-j17-red-crayon-dsk", 3, 2, "B"),
    ("jp-j17-chalk-outline-dc", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 320
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J17 Japanese Horror & Occult - Batch j17_b05 School Ghost Stories, Hanako-san, Science & Music Room (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (256 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j17-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_hanako_stall_3()
    gen_anatomy_model_s()
    gen_skeleton_stand()
    gen_music_piano_gh()
    gen_beethoven_bust_w()
    gen_cursed_chalkbd()
    gen_mirror_hall_crk()
    gen_locked_inciner()
    gen_red_crayon_dsk()
    gen_chalk_outline_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
