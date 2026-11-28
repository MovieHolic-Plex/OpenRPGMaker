#!/usr/bin/env python3
"""OGv2 Phase-3 P3-07 — Campus Gymnasium, Auditorium Stage, Clubroom & Dormitory (6 sprites).

Pure 1-Pass generator locked strictly to `harness/object-gen-v2/palettes/fable-city.json`:
  1. mc-ogv2-gym-vault-ballcage.png   (48x32) — Wooden 6-tier vaulting box & wheeled ball cage
  2. mc-ogv2-gym-wall-pads-hoop.png   (48x48) — Wall-mounted glass basketball hoop & blue wall pads
  3. mc-ogv2-stage-podium-flag.png    (64x48) — Auditorium velvet backdrop, Taegeukgi & walnut podium
  4. mc-ogv2-clubroom-clutter-set.png (48x32) — Student clubroom camel sofa, acoustic guitar & gear rack
  5. mc-ogv2-dorm-washer-tower.png    (32x48) — Dorm laundry twin stacked coin washer-dryer units
  6. mc-ogv2-dorm-lobby-gate-locker.png (48x32) — Dorm biometric flap turnstile & orange/grey parcel locker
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
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = load_ramps(PALETTE_PATH)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def rrect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int] | None = None,
        cut: int = 1,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = min(x - x0, x1 - x)
                dy = min(y - y0, y1 - y)
                if dx + dy < cut:
                    continue
                is_edge = (
                    x == x0
                    or x == x1
                    or y == y0
                    or y == y1
                    or (dx + dy == cut)
                )
                self.set(x, y, border if (border and is_edge) else fill)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int] | None = None,
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    if border is not None:
                        edge = False
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                            if ((nx - cx) / rx) ** 2 + ((ny - cy) / ry) ** 2 > 1.0:
                                edge = True
                                break
                        self.set(x, y, border if edge else fill)
                    else:
                        self.set(x, y, fill)


# ==============================================================================
# 1. mc-ogv2-gym-vault-ballcage.png (48x32, 3x2 tiles)
# ==============================================================================
def gen_gym_vault_ballcage() -> Image.Image:
    c = Canvas(48, 32)
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    cr = R["cream"]
    kn = R["kinari"]
    bl = R["blue"]
    nv = R["navy"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]

    # --- Left: Padded Royal-Blue Gym Landing Mat (x=1..24, y=20..30) ---
    c.hline(2, 24, 30, kr[0])  # floor contact shadow
    c.rrect(1, 20, 24, 29, bl[3], border=nv[0], cut=1)
    # 3/4 top surface of landing mat
    c.hline(2, 23, 21, bl[5])
    c.hline(2, 23, 22, bl[4])
    c.rect(2, 23, 23, 27, bl[3])
    # Mat stitched fold seam & side carry handles
    c.vline(12, 21, 27, bl[2])
    c.hline(2, 23, 28, bl[2])
    c.hline(0, 1, 25, nv[1])
    c.hline(24, 25, 25, nv[1])
    # Cast shadow of vaulting box onto blue mat
    c.rect(5, 25, 22, 27, nv[2])

    # --- Left: Korean 6-Tier Tapered Wooden Vaulting Box (뜀틀, x=4..21, y=4..26) ---
    # 6 stacked trapezoidal tiers from bottom (tier 6) up to top (tier 1)
    tiers = [
        (4, 21, 24, 26, True),   # tier 6 (base)
        (4, 21, 21, 23, False),  # tier 5
        (5, 20, 18, 20, True),   # tier 4
        (5, 20, 15, 17, False),  # tier 3
        (6, 19, 12, 14, True),   # tier 2
        (6, 19, 9, 11, False),   # tier 1 (under pad)
    ]
    for x0, x1, y0, y1, has_grip in tiers:
        c.rect(x0, y0, x1, y1, cd[3])
        c.vline(x0, y0, y1, wd[0])
        c.vline(x1, y0, y1, wd[0])
        # Left-lit varnished wood gradient + finger-joint ticks on corners
        c.rect(x0 + 1, y0, (x0 + x1) // 2, y1 - 1, cd[4])
        c.vline(x0 + 1, y0, y1 - 1, cd[5])
        c.rect((x0 + x1) // 2 + 1, y0, x1 - 1, y1 - 1, fw[3])
        c.vline(x1 - 1, y0, y1 - 1, wd[4])
        # Finger-joint corner ticks
        c.set(x0 + 1, y0 + 1, wd[3])
        c.set(x1 - 1, y0 + 1, cd[4])
        # Horizontal tier separation groove
        c.hline(x0 + 1, x1 - 1, y1, wd[1])
        # Recessed oval hand-grip slot on alternating tiers
        if has_grip:
            gx = (x0 + x1) // 2
            c.hline(gx - 1, gx + 1, y0 + 1, dw[0])
            c.set(gx - 2, y0 + 1, wd[2])

    # Non-slip dark rubber corner pads at bottom of tier 6
    c.rect(4, 25, 6, 26, kr[1])
    c.rect(19, 25, 21, 26, kr[1])

    # 3/4 Padded Cream Canvas Saddle Top (x=6..19, y=4..9)
    c.rrect(6, 4, 19, 9, cr[5], border=wd[0], cut=1)
    # 3/4 bright cream canvas top plane (y=5..7)
    c.hline(7, 18, 5, cr[6])
    c.hline(7, 18, 6, cr[5])
    c.hline(7, 18, 7, kn[4])
    # Classic Korean gym red/brown leather corner reinforcements on vault top
    c.rect(7, 5, 8, 8, R["brick"][4])
    c.vline(7, 5, 8, R["brick"][5])
    c.rect(17, 5, 18, 8, R["brick"][3])
    # Front padded canvas overhang lip (y=8)
    c.hline(7, 18, 8, cr[3])
    c.hline(9, 16, 8, cr[4])

    # --- Right: Wheeled Blue Steel Wire Ball Cage (x=26..46, y=5..30) ---
    # 4 swivel caster wheels & floor contact shadows
    c.hline(27, 45, 30, kr[0])
    for wx in (27, 43):
        c.rect(wx, 27, wx + 2, 29, kr[1])
        c.set(wx + 1, 27, st[5])  # chrome caster fork
        c.set(wx + 1, 29, kr[2])  # wheel tread
    # Rear inner caster wheel hints
    c.rect(30, 26, 31, 27, kr[2])
    c.rect(40, 26, 41, 27, kr[2])

    # Dark cage interior backdrop behind balls (x=27..44, y=7..26)
    c.rect(27, 7, 44, 26, nv[0])
    c.rect(28, 8, 43, 25, nv[1])
    # Back top rim of open 3/4 wire cage (y=6..7)
    c.hline(27, 44, 6, nv[0])
    c.hline(28, 43, 7, bl[4])

    # Helper to draw basketballs & Korean school volleyballs inside cage
    def draw_basketball(bx: float, by: float, r: float) -> None:
        c.disc(bx, by, r, r, og[3], border=og[0])
        c.disc(bx - 0.5, by - 0.5, max(1.0, r - 1.1), max(1.0, r - 1.1), og[4])
        c.set(int(bx - 1), int(by - 1), og[5])  # specular highlight
        # Classic dark curved seam cross
        c.hline(int(bx - r + 1), int(bx + r - 1), int(by), og[1])
        c.vline(int(bx), int(by - r + 1), int(by + r - 1), og[1])

    def draw_volleyball(vx: float, vy: float, r: float) -> None:
        c.disc(vx, vy, r, r, wh[5], border=cw[0])
        c.disc(vx - 0.4, vy - 0.4, max(1.0, r - 1.0), max(1.0, r - 1.0), wh[6])
        # Blue & yellow panel swirls (classic school volleyball)
        c.hline(int(vx - 1), int(vx + 1), int(vy - 1), R["yellow"][4])
        c.hline(int(vx - 1), int(vx + 1), int(vy + 1), bl[4])
        c.set(int(vx - 1), int(vy), wh[6])

    # Lower tier balls (y=15..25) visible behind wire grid
    draw_basketball(30.5, 22.0, 2.8)
    draw_volleyball(35.5, 22.5, 2.7)
    draw_basketball(41.0, 22.0, 2.8)
    draw_volleyball(30.5, 16.5, 2.7)
    draw_basketball(36.0, 16.5, 2.9)
    draw_volleyball(41.5, 16.5, 2.7)

    # Top heap of balls peeking in 3/4 open mouth of cart (y=5..13)
    draw_basketball(31.0, 9.0, 3.1)
    draw_volleyball(36.5, 8.2, 3.0)
    draw_basketball(41.5, 9.2, 3.0)
    draw_volleyball(33.8, 11.2, 2.7)
    draw_basketball(39.0, 11.2, 2.8)

    # Front & side steel wire mesh grid drawn OVER lower balls (y=12..25)
    for vx in (30, 33, 36, 39, 42):
        for vy in range(12, 26):
            # Crisp light steel wire with subtle break so balls stay vivid
            c.set(vx, vy, st[5] if vy % 2 == 0 else st[3])
    for hy in (15, 19, 23):
        c.hline(28, 43, hy, st[4])
        for vx in (30, 33, 36, 39, 42):
            c.set(vx, hy, st[6])  # welded wire node highlight

    # Blue powder-coated tubular steel outer frame & 3/4 front top rail
    c.vline(26, 8, 26, nv[0])
    c.vline(27, 8, 26, bl[4])
    c.vline(44, 8, 26, bl[3])
    c.vline(45, 8, 26, nv[0])
    # Side angled 3/4 top rim connecting back (y=6) to front (y=11)
    c.line(26, 8, 28, 6, bl[5])
    c.line(45, 8, 43, 6, bl[4])
    # Front horizontal tubular steel rim (y=11..12)
    c.hline(27, 44, 11, bl[5])
    c.hline(27, 44, 12, nv[1])
    # Bottom blue tubular steel base rail (y=25..26)
    c.hline(27, 44, 25, bl[4])
    c.hline(26, 45, 26, nv[0])
    # Center hinged padlock latch plate on front mesh (x=35..37, y=12..14)
    c.rect(35, 12, 37, 14, st[5])
    c.set(36, 14, R["yellow"][4])  # tiny brass padlock
    # Side push-handle bar jutting out on right (x=45..47, y=10..16)
    c.hline(45, 47, 10, st[5])
    c.vline(47, 10, 16, st[4])
    c.hline(45, 47, 16, st[2])

    return c.im


# ==============================================================================
# 2. mc-ogv2-gym-wall-pads-hoop.png (48x48, 3x3 tiles)
# ==============================================================================
def gen_gym_wall_pads_hoop() -> Image.Image:
    c = Canvas(48, 48)
    cc = R["concrete"]
    cr = R["cream"]
    st = R["steel"]
    gl = R["glass"]
    tl = R["tile"]
    bl = R["blue"]
    nv = R["navy"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    fw = R["floorwood"]
    kr = R["kuro"]

    # --- Gym Hardwood Baseboard & Contact Shadow (x=2..45, y=44..46) ---
    c.hline(2, 45, 46, kr[0])
    c.hline(3, 44, 45, fw[2])
    c.hline(3, 44, 44, fw[4])

    # --- Upper Gym Acoustic Wall Backdrop & 3/4 Top Wall Header (x=2..45, y=2..25) ---
    c.rrect(2, 2, 45, 45, cc[5], border=cc[0], cut=1)
    # 3/4 top wall thickness ledge (y=2..5)
    c.hline(3, 44, 3, cr[6])
    c.hline(3, 44, 4, cc[6])
    c.hline(3, 44, 5, cc[3])
    # Subtle horizontal acoustic wood/plaster gym wall slats (y=6..24)
    for y in range(6, 25):
        tone = cr[5] if y % 3 != 0 else cc[4]
        c.hline(3, 44, y, tone)
    # Side steel wall pilasters (x=3..4 and x=43..44)
    c.vline(3, 5, 24, st[5])
    c.vline(4, 5, 24, st[3])
    c.vline(43, 5, 24, st[3])
    c.vline(44, 5, 24, st[2])

    # --- Wall-Mounted Steel Truss Frame Projecting in 3/4 View (y=4..16) ---
    # Cast shadow of truss + backboard onto acoustic wall
    c.rect(10, 10, 39, 24, cc[2])
    # Wall anchor plates (left x=11..14, right x=33..36, y=4..8)
    for ax in (11, 33):
        c.rect(ax, 4, ax + 3, 8, st[2])
        c.set(ax + 1, 5, st[5])
        c.set(ax + 2, 7, st[5])
    # Diagonal steel cross-braces behind glass
    c.line(13, 5, 24, 12, st[1])
    c.line(34, 5, 23, 12, st[1])
    # 3/4 top projecting steel support arms sloping down-forward to backboard top
    c.line(12, 5, 10, 8, st[5])
    c.line(13, 5, 11, 8, st[3])
    c.line(35, 5, 37, 8, st[4])
    c.line(34, 5, 36, 8, st[2])
    # Horizontal top truss spreader bar
    c.hline(12, 35, 6, st[3])

    # --- Lower 3 Padded Royal-Blue Gym Safety Wall Mats (x=3..44, y=24..44) ---
    # 3/4 top foam bevel across the 3 safety pads (y=24..25) catching overhead gym lights
    c.hline(3, 44, 24, nv[0])
    pads = [(3, 16), (17, 30), (31, 44)]
    for px0, px1 in pads:
        # 3/4 top vinyl thickness lip
        c.hline(px0 + 1, px1 - 1, 25, bl[5])
        c.hline(px0 + 1, px1 - 1, 26, bl[4])
        # Padded vinyl face (y=27..43)
        c.rect(px0, 27, px1, 43, bl[3])
        c.vline(px0, 25, 43, nv[1])
        c.vline(px1, 25, 43, nv[0])
        # Plump vertical foam highlight on left third, deeper shade on right/bottom
        c.rect(px0 + 1, 27, px0 + 4, 42, bl[4])
        c.vline(px0 + 2, 28, 41, bl[5])
        c.vline(px1 - 1, 27, 43, bl[2])
        c.hline(px0 + 1, px1 - 1, 42, bl[2])
        c.hline(px0 + 1, px1 - 1, 43, nv[2])
        # Top & bottom stitched vinyl flange tabs
        c.hline(px0 + 2, px1 - 2, 27, bl[2])
        c.set(px0 + 2, 25, st[5])
        c.set(px1 - 2, 25, st[5])

    # Cast drop shadow of overhanging backboard & net onto center blue pad
    c.rect(19, 25, 29, 31, nv[1])

    # --- Tempered-Glass Basketball Backboard (x=8..39, y=8..23) ---
    # Outer brushed aluminum frame + 3/4 top thickness bezel
    c.rrect(8, 8, 39, 22, st[5], border=st[0], cut=1)
    c.hline(9, 38, 8, wh[6])  # crisp 3/4 top aluminum edge
    c.hline(9, 38, 9, st[6])
    # Tempered glass pane (x=10..37, y=10..20)
    for y in range(10, 21):
        for x in range(10, 38):
            diag = x + y
            # Visible steel strut silhouettes behind translucent glass
            if x in (12, 13, 34, 35) or y == 14:
                col = gl[2]
            elif diag in (26, 27, 36, 37):
                col = gl[6] if diag in (26, 36) else gl[5]
            elif y < 15:
                col = gl[4]
            else:
                col = tl[4]
            c.set(x, y, col)

    # Crisp white regulation shooter's inner target box (x=19..28, y=13..19)
    c.hline(19, 28, 13, wh[6])
    c.hline(19, 28, 19, wh[6])
    c.vline(19, 13, 19, wh[6])
    c.vline(28, 13, 19, wh[6])

    # Royal-blue safety foam bottom bumper along lower backboard edge (x=8..39, y=21..23)
    c.rect(8, 21, 39, 23, bl[4])
    c.hline(9, 38, 21, bl[5])
    c.hline(8, 39, 23, nv[0])
    c.vline(8, 21, 23, nv[0])
    c.vline(39, 21, 23, nv[0])

    # --- Breakaway Orange Steel Rim & Woven White Cord Net (x=18..29, y=18..30) ---
    # Heavy orange breakaway spring bracket (x=21..26, y=18..20)
    c.rect(21, 18, 26, 20, og[3])
    c.hline(22, 25, 18, og[5])
    # 3/4 Elliptical Orange Rim (cx=23.5, cy=21.0, rx=5.2, ry=2.2)
    c.disc(23.5, 21.0, 5.2, 2.2, og[4], border=og[1])
    c.disc(23.5, 21.0, 3.4, 1.0, gl[2])  # open hoop interior
    c.hline(20, 27, 19, og[5])            # top specular rim gleam

    # Tapered Woven White Nylon Net (y=23..30)
    net_spans = [
        (23, 19, 28),
        (24, 19, 28),
        (25, 20, 27),
        (26, 20, 27),
        (27, 21, 26),
        (28, 21, 26),
        (29, 21, 26),
    ]
    for ny, nx0, nx1 in net_spans:
        for nx in range(nx0, nx1 + 1):
            if nx in (nx0, nx1):
                c.set(nx, ny, wh[5])
            elif (nx + ny) % 2 == 0:
                c.set(nx, ny, wh[6] if nx < 24 else cw[4])
    # Crisp flared net cord tips at bottom (y=30)
    for nx in (21, 23, 24, 26):
        c.set(nx, 30, wh[5])

    return c.im


# ==============================================================================
# 3. mc-ogv2-stage-podium-flag.png (64x48, 4x3 tiles)
# ==============================================================================
def gen_stage_podium_flag() -> Image.Image:
    c = Canvas(64, 48)
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    cr = R["cream"]
    kn = R["kinari"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    wh = R["white"]
    bl = R["blue"]
    fl = R["foliage"]
    md = R["midori"]
    pk = R["pink"]
    st = R["steel"]
    kr = R["kuro"]

    # --- 1) Raised Hardwood Auditorium Stage Deck (x=2..61, y=32..41) ---
    c.hline(3, 60, 41, kr[0])
    # 3/4 polished maple stage floor planks (y=32..37)
    for y in range(32, 38):
        tone = cd[5] if y < 34 else (fw[4] if y < 36 else fw[3])
        c.hline(2, 61, y, tone)
    # Subtle plank joints
    for px in range(8, 58, 8):
        c.vline(px, 32, 37, fw[2])
    # Brass stage stair nosing & dark walnut stage fascia (y=38..40)
    c.hline(2, 61, 38, yl[4])
    c.rect(2, 39, 61, 40, dw[2])
    c.vline(1, 33, 40, dw[0])
    c.vline(62, 33, 40, dw[0])

    # --- 2) Center Pleated Cream Ceremony Backdrop Wall (x=14..49, y=7..33) ---
    for x in range(14, 50):
        pleat = (x - 14) % 4
        col = cr[6] if pleat == 0 else (cr[5] if pleat in (1, 3) else kn[3])
        c.vline(x, 7, 33, col)
    c.hline(14, 49, 8, kn[2])  # shadow directly under valance fringe
    c.hline(14, 49, 33, cd[2])

    # --- 3) Left & Right Heavy Pleated Crimson Velvet Stage Curtains ---
    def draw_curtain_wing(x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            fold = (x - x0) % 4
            if fold == 0:
                col = rd[3]
            elif fold == 1:
                col = rd[4]
            elif fold == 2:
                col = rd[2]
            else:
                col = mp[1]
            c.vline(x, 6, 35, col)
        # Outer contour & pooled bottom hem with gold fringe
        c.vline(x0, 5, 35, mp[0])
        c.vline(x1, 6, 35, mp[0])
        c.hline(x0 + 1, x1 - 1, 35, yl[3])
        c.hline(x0, x1, 36, mp[0])
        # Golden braided tie-back sash cinching curtain waist (y=22..24)
        c.hline(x0 + 1, x1 - 1, 22, yl[5])
        c.hline(x0 + 1, x1 - 1, 23, yl[3])
        tx = (x0 + x1) // 2
        c.vline(tx, 24, 27, yl[4])  # hanging gold tassel

    draw_curtain_wing(2, 14)
    draw_curtain_wing(49, 61)

    # --- 4) Top 3/4 Walnut Cornice & Scalloped Crimson Velvet Valance (x=1..62, y=1..9) ---
    # 3/4 top proscenium beam
    c.rrect(1, 1, 62, 5, dw[3], border=dw[0], cut=1)
    c.hline(2, 61, 2, cd[4])
    c.hline(2, 61, 3, wd[3])
    c.hline(2, 61, 4, yl[4])  # gold molding strip
    # Scalloped crimson valance pelmet (y=5..8) + golden fringe (y=8..9)
    for x in range(2, 62):
        sw = (x - 2) % 8
        bottom_y = 7 if sw in (0, 7) else 8
        tone = rd[3] if sw in (2, 3, 4) else (rd[2] if sw in (1, 5) else mp[2])
        c.vline(x, 5, bottom_y, tone)
        c.set(x, bottom_y + 1, yl[4] if x % 2 == 0 else yl[3])

    # --- 5) Framed Korean Taegeukgi Flag Centered on Wall (x=23..40, y=10..21) ---
    c.rect(23, 22, 40, 22, kn[2])  # subtle frame wall shadow
    # Carved walnut + gold inner fillet frame
    c.rrect(23, 10, 40, 21, wd[3], border=dw[0], cut=1)
    c.hline(24, 39, 10, cd[4])
    c.rect(24, 11, 39, 20, yl[3])
    # Crisp white flag field (x=25..38, y=12..19)
    c.rect(25, 12, 38, 19, wh[6])
    c.hline(25, 38, 19, wh[5])
    # Center Taegeuk symbol (x=30..33, y=14..17): upper red, lower blue with yin-yang swirl
    c.hline(30, 33, 14, rd[3])
    c.hline(30, 33, 15, rd[4])
    c.hline(30, 33, 16, bl[3])
    c.hline(30, 33, 17, bl[2])
    # Swirl interlock + corner rounding
    c.set(30, 14, wh[6])
    c.set(33, 14, wh[6])
    c.set(30, 17, wh[6])
    c.set(33, 17, wh[6])
    c.set(30, 16, rd[3])  # red swirl lobe left
    c.set(33, 15, bl[3])  # blue swirl lobe right
    # 4 corner black trigrams (Geon, Gon, Gam, Ri — crisp diagonal 2px/3px strokes, zero text)
    c.line(26, 14, 28, 13, kr[1])
    c.set(27, 14, kr[2])
    c.line(35, 13, 37, 14, kr[1])
    c.set(36, 14, kr[2])
    c.line(26, 17, 28, 18, kr[1])
    c.set(27, 17, kr[2])
    c.line(35, 18, 37, 17, kr[1])
    c.set(36, 17, kr[2])

    # --- 6) Left Ceremonial Floral Stand & Right Potted Stage Palm ---
    # Left standing flower wreath/bouquet tripod (x=11..20, y=20..41)
    c.line(15, 30, 12, 40, wd[2])
    c.line(16, 30, 19, 40, wd[2])
    c.vline(15, 30, 40, yl[3])
    # Lush foliage crown (cx=15.5, cy=25.5)
    c.disc(15.5, 25.5, 4.8, 4.8, fl[3], border=fl[0])
    c.disc(15.0, 25.0, 3.6, 3.6, fl[4])
    # Festive blossoms (pink, red, yellow, white)
    for bx, by, bcol in (
        (14, 23, pk[5]), (17, 23, wh[6]), (13, 25, rd[4]),
        (16, 25, yl[5]), (18, 26, pk[4]), (14, 27, wh[6]), (16, 27, rd[4]),
    ):
        c.set(bx, by, bcol)
    # Ceremonial pink/red silk ribbon bow cascading below flowers (no text)
    c.rect(14, 29, 17, 30, pk[4])
    c.vline(14, 31, 35, pk[5])
    c.vline(17, 31, 35, rd[4])

    # Right porcelain pot & emerald stage palm (x=44..52, y=23..40)
    # Arching palm fronds
    c.line(48, 33, 44, 26, fl[4])
    c.line(48, 33, 46, 24, fl[5])
    c.line(48, 33, 49, 23, fl[5])
    c.line(48, 33, 52, 26, fl[3])
    c.disc(48.0, 28.5, 3.5, 3.0, fl[3])
    c.set(47, 27, fl[6])
    c.set(49, 28, md[5])
    # White & blue porcelain pot on walnut stand (x=46..50, y=33..40)
    c.rrect(46, 33, 50, 38, wh[5], border=bl[1], cut=1)
    c.hline(47, 49, 34, bl[4])
    c.hline(47, 49, 35, wh[6])
    c.hline(46, 50, 39, dw[2])
    c.set(46, 40, dw[0])
    c.set(50, 40, dw[0])

    # --- 7) Principal's Carved Walnut Podium with Dual Gooseneck Mics (x=24..39, y=22..46) ---
    c.hline(24, 39, 46, kr[0])  # front contact shadow
    # Stepped carved walnut base plinth (x=24..39, y=43..45)
    c.rrect(24, 43, 39, 45, wd[3], border=dw[0], cut=1)
    c.hline(25, 38, 43, cd[4])
    # Main podium column (x=25..38, y=31..43)
    c.rect(25, 31, 38, 43, wd[3])
    c.vline(25, 31, 43, dw[0])
    c.vline(38, 31, 43, dw[0])
    # Left-lit chamfered walnut pilasters
    c.vline(26, 31, 42, cd[4])
    c.vline(27, 31, 42, wd[4])
    c.vline(36, 31, 42, wd[2])
    c.vline(37, 31, 42, dw[2])
    # Recessed front panel (x=28..35, y=32..41)
    c.rect(28, 32, 35, 41, dw[2])
    c.hline(28, 35, 32, dw[0])
    c.hline(28, 35, 41, cd[3])
    # Circular golden school crest emblem in center (x=30..33, y=35..38)
    c.disc(31.5, 36.5, 2.2, 2.2, yl[4], border=yl[1])
    c.set(31, 36, yl[5])
    c.set(32, 37, bl[3])

    # 3/4 Slanted Walnut Reading Desk Top (x=23..40, y=26..31)
    c.rrect(23, 26, 40, 31, cd[4], border=dw[0], cut=1)
    c.hline(24, 39, 27, cd[5])
    c.hline(24, 39, 28, cd[4])
    c.hline(24, 39, 30, wd[2])
    # Open white speech binder on slanted lectern + water glass
    c.rect(28, 27, 34, 29, wh[6])
    c.vline(31, 27, 29, cw_mid := R["coolwhite"][3])
    c.set(36, 28, R["glass"][5])
    c.set(36, 27, wh[6])

    # Dual Gooseneck Microphones rising from podium top (y=22..26)
    c.vline(27, 24, 26, st[4])
    c.set(28, 23, st[5])
    c.rect(29, 22, 30, 23, kr[1])  # left mic capsule
    c.vline(36, 24, 26, st[4])
    c.set(35, 23, st[5])
    c.rect(33, 22, 34, 23, kr[1])  # right mic capsule

    return c.im


# ==============================================================================
# 4. mc-ogv2-clubroom-clutter-set.png (48x32, 3x2 tiles)
# ==============================================================================
def gen_clubroom_clutter_set() -> Image.Image:
    c = Canvas(48, 32)
    cd = R["cedar"]
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    bl = R["blue"]
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]

    # --- 1) Left: Worn Camel Faux-Leather 2-Seater Club Sofa (x=1..24, y=9..30) ---
    c.hline(2, 23, 30, kr[0])  # floor contact shadow
    # Short darkwood sofa block feet (y=28..29)
    c.rect(3, 28, 5, 29, dw[1])
    c.rect(20, 28, 22, 29, dw[1])

    # 3/4 Camel Backrest (x=2..23, y=9..19)
    c.rrect(2, 9, 23, 19, cd[4], border=wd[0], cut=1)
    # 3/4 top bolster plane of backrest (y=10..12)
    c.hline(3, 12, 10, cd[6])
    c.hline(13, 22, 10, cd[5])
    c.hline(3, 22, 11, cd[5])
    # Center cushion seam & lived-in leather creases
    c.vline(12, 10, 18, wd[2])
    c.vline(13, 11, 18, cd[5])
    c.line(6, 14, 8, 16, ch[4])
    c.line(17, 13, 15, 16, ch[4])

    # Draped teal/cream student club hoodie/throw over top-left backrest (x=3..8, y=9..15)
    c.rrect(3, 9, 8, 15, tl[3], border=tl[0], cut=1)
    c.hline(4, 7, 10, tl[5])
    c.hline(4, 7, 12, cr[5])  # sporty stripe on throw/hoodie
    c.hline(4, 7, 13, tl[4])

    # Deep 3/4 Seat Cushions (x=4..21, y=18..24) + Front Apron (y=24..28)
    c.rect(4, 18, 21, 27, cd[3])
    c.hline(4, 21, 28, wd[0])
    # 3/4 seat cushion top plane (y=18..22)
    c.rect(4, 18, 12, 22, cd[5])
    c.rect(13, 18, 21, 22, cd[4])
    c.hline(5, 11, 19, cd[6])
    c.vline(12, 18, 26, wd[2])  # center seat cushion split
    # Plump front seat roll & worn lower skirt (y=23..27)
    c.hline(4, 21, 23, ch[5])
    c.hline(4, 21, 24, ch[4])
    c.hline(4, 21, 26, wd[3])
    c.hline(4, 21, 27, wd[2])

    # Two mismatched throw pillows (left coral-red x=5..9, right mustard/blue x=16..20)
    c.rrect(5, 15, 9, 20, rd[3], border=rd[0], cut=1)
    c.hline(6, 8, 16, rd[4])
    c.set(7, 17, R["pink"][5])
    c.rrect(16, 15, 20, 20, yl[4], border=yl[1], cut=1)
    c.hline(17, 19, 16, yl[5])
    c.hline(17, 19, 18, bl[3])

    # Rolled Padded Armrests (left x=1..4, right x=21..24, y=14..27)
    c.rrect(1, 14, 4, 27, cd[4], border=wd[0], cut=1)
    c.hline(2, 3, 15, cd[6])
    c.vline(2, 16, 25, cd[5])
    c.rrect(21, 14, 24, 27, cd[3], border=wd[0], cut=1)
    c.hline(22, 23, 15, cd[5])
    c.vline(22, 16, 25, ch[4])

    # --- 2) Center: Acoustic Guitar on Black A-Frame Stand (x=25..33, y=5..30) ---
    c.hline(25, 32, 30, kr[0])
    # Black steel A-frame stand legs & cradle arms
    c.line(27, 25, 25, 29, kr[1])
    c.line(30, 25, 32, 29, kr[1])
    c.set(25, 29, kr[2])
    c.set(32, 29, kr[2])

    # Acoustic Guitar Body (upper bout y=15..18, waist y=19, lower bout y=20..26)
    # 3/4 mahogany side depth rim on right edge
    c.vline(31, 16, 18, wd[2])
    c.vline(32, 20, 25, wd[2])
    c.vline(33, 21, 24, wd[0])
    # Upper bout (x=26..31, y=15..18)
    c.rrect(26, 15, 31, 19, yl[4], border=wd[0], cut=1)
    c.rect(27, 16, 29, 18, cr[5])
    # Lower bout (x=25..32, y=19..26)
    c.rrect(25, 19, 32, 26, yl[4], border=wd[0], cut=2)
    c.rect(26, 20, 30, 24, cr[5])
    c.vline(30, 20, 24, og[4])
    # Soundhole, pickguard & rosewood bridge
    c.rect(28, 18, 29, 19, dw[0])
    c.set(30, 19, R["brick"][2])  # tortoiseshell pickguard
    c.set(30, 20, R["brick"][2])
    c.hline(27, 30, 23, dw[1])    # rosewood bridge
    c.hline(28, 29, 23, wh[6])    # bone saddle

    # Rosewood Neck & Headstock (x=28..29, y=5..16)
    c.rect(28, 8, 29, 16, dw[1])
    for fy in (9, 11, 13, 15):
        c.set(28, fy, cr[5])  # fret glints
    # Headstock (x=28..29, y=5..7) + silver tuning pegs
    c.rect(28, 5, 29, 7, dw[2])
    c.set(27, 5, st[6])
    c.set(27, 7, st[5])
    c.set(30, 5, st[6])
    c.set(30, 7, st[5])

    # --- 3) Right: Steel Club Gear Shelf with Trophy, Electric Kettle & Boxes (x=34..46, y=1..30) ---
    c.hline(34, 46, 30, kr[0])
    # Rear steel posts
    c.vline(35, 6, 28, st[2])
    c.vline(44, 6, 28, st[1])

    # Shelf 3 (Bottom, y=27..28) + Stacked Kraft Club Supply Boxes (y=19..26)
    c.hline(34, 46, 27, st[4])
    c.hline(34, 46, 28, st[2])
    # Bottom large cardboard box (x=35..44, y=22..26)
    c.rrect(35, 22, 44, 26, cd[4], border=wd[1], cut=0)
    c.hline(35, 44, 22, cd[5])
    c.hline(38, 41, 22, wh[5])  # white packing tape
    c.vline(39, 23, 24, wh[5])
    c.rect(36, 24, 37, 25, bl[4])  # blue club category label
    # Upper smaller tilted supply box (x=36..43, y=18..21)
    c.rect(36, 18, 43, 21, R["straw"][4])
    c.hline(36, 43, 18, R["straw"][5])
    c.hline(36, 43, 21, wd[2])
    c.rect(40, 19, 41, 20, rd[4])  # red label sticker

    # Shelf 2 (Middle, y=16..17) + Cordless Electric Kettle & Club Mugs (y=10..15)
    c.hline(34, 46, 16, st[5])
    c.hline(34, 46, 17, st[2])
    # Cordless Electric Kettle (전기포트, x=35..40, y=10..15)
    c.hline(36, 39, 15, kr[1])      # black heating base
    c.rect(36, 11, 39, 14, cw[5])   # brushed white/silver kettle body
    c.vline(36, 11, 14, wh[6])
    c.vline(38, 12, 14, bl[4])      # glowing blue water gauge window
    c.hline(36, 39, 10, kr[1])      # hinged lid
    c.set(35, 11, cw[5])            # pouring spout
    c.vline(40, 11, 14, kr[1])      # black handle loop
    # Two ceramic student mugs (x=42..44, y=13..15)
    c.rect(42, 13, 43, 15, og[4])
    c.hline(42, 43, 13, wh[6])
    c.rect(44, 13, 45, 15, tl[4])

    # Shelf 1 (Top, y=7..8) + Golden Championship Trophy & Club Binders (y=1..6)
    c.hline(34, 46, 6, st[3])
    c.hline(34, 46, 7, st[5])
    c.hline(34, 46, 8, st[2])
    # Golden club trophy cup (x=35..39, y=1..6)
    c.hline(36, 38, 1, yl[5])
    c.rect(36, 2, 38, 3, yl[4])
    c.set(35, 2, yl[3])  # left cup handle
    c.set(39, 2, yl[3])  # right cup handle
    c.set(37, 4, yl[4])  # stem
    c.hline(36, 38, 5, dw[1])
    c.hline(36, 38, 6, dw[2])
    # Upright archival club binders on top-right (x=41..44, y=2..6)
    c.vline(41, 2, 6, bl[4])
    c.vline(42, 2, 6, bl[2])
    c.vline(43, 2, 6, rd[4])
    c.vline(44, 2, 6, cr[5])
    c.set(41, 4, wh[6])
    c.set(43, 4, wh[6])

    # Front slotted steel corner posts drawn crisp in foreground (x=34 and x=45)
    c.vline(34, 6, 29, st[4])
    c.vline(45, 6, 29, st[3])
    for py in range(8, 29, 3):
        c.set(34, py, st[1])
        c.set(45, py, st[1])

    return c.im


# ==============================================================================
# 5. mc-ogv2-dorm-washer-tower.png (32x48, 2x3 tiles)
# ==============================================================================
def gen_dorm_washer_tower() -> Image.Image:
    c = Canvas(32, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gl = R["glass"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    yl = R["yellow"]
    pk = R["pink"]
    kr = R["kuro"]

    # --- Floor Contact Shadow & Anti-Vibration Rubber Feet (x=2..29, y=44..46) ---
    c.hline(2, 29, 46, kr[0])
    for fx in (3, 12, 17, 26):
        c.rect(fx, 44, fx + 2, 45, kr[1])

    # --- Twin Stacked Commercial Washer-Dryer Cabinet Body (Left x=2..15, Right x=16..29, y=6..44) ---
    c.rrect(2, 6, 29, 44, wh[5], border=cw[0], cut=1)
    # 3/4 Top Silver/White Deck Plane (y=6..10)
    c.hline(3, 28, 7, wh[6])
    c.hline(3, 28, 8, wh[5])
    c.hline(3, 28, 9, cw[4])
    c.hline(3, 28, 10, cw[2])
    # Center vertical split between Left Tower (x=2..15) and Right Tower (x=16..29)
    c.vline(15, 7, 44, cw[1])
    c.vline(16, 7, 44, cw[0])
    # Left specular edge & right 3/4 shaded edge
    c.vline(3, 10, 43, wh[6])
    c.vline(17, 10, 43, wh[6])
    c.vline(14, 10, 43, cw[3])
    c.vline(28, 10, 43, cw[3])

    # --- Helper to draw Front-Load Chrome Drum Door with Tumbling Blue Laundry ---
    def draw_drum_door(cx: float, cy: float, active_foam: bool, accent: tuple[int, int, int, int]) -> None:
        # Drop shadow under convex chrome bezel
        c.disc(cx + 0.3, cy + 0.6, 4.8, 4.8, cw[2])
        # Outer brushed-silver chrome ring
        c.disc(cx, cy, 4.6, 4.6, st[5], border=st[1])
        c.disc(cx - 0.3, cy - 0.3, 3.8, 3.8, st[6])
        # Deep tempered-glass drum window
        c.disc(cx, cy, 3.1, 3.1, nv[0], border=st[2])
        ix, iy = int(cx), int(cy)
        # Tumbling blue & pastel student laundry inside drum!
        c.rect(ix - 2, iy, ix + 1, iy + 2, bl[3])
        c.rect(ix - 1, iy - 1, ix + 2, iy + 1, bl[4])
        c.set(ix - 1, iy + 1, bl[5])
        c.set(ix + 1, iy + 1, accent)
        if active_foam:
            # Soapy white wash suds & water meniscus + glass glare
            c.hline(ix - 2, ix + 2, iy, wh[6])
            c.set(ix - 2, iy - 1, gl[6])
            c.set(ix + 1, iy - 2, wh[6])
        else:
            # Diagonal tempered-glass specular reflection on dryer window
            c.line(ix - 2, iy - 1, ix, iy - 2, gl[6])
            c.set(ix - 1, iy - 2, wh[6])
        # Ergonomic silver latch handle on right side of bezel
        c.vline(int(cx + 4), iy - 1, iy + 1, st[3])
        c.set(int(cx + 4), iy, st[6])

    # --- Upper Stacked Commercial Dryers (y=11..23) ---
    for tx in (3, 17):
        # Upper lint/brand trim line (zero letters)
        c.hline(tx, tx + 10, 11, cw[4])
    draw_drum_door(8.5, 17.5, active_foam=False, accent=wh[5])
    draw_drum_door(22.5, 17.5, active_foam=False, accent=pk[4])

    # --- Center Chest-Height Commercial Coin & RF-Card Control Bridge (y=24..28) ---
    c.rect(3, 24, 28, 28, st[2])
    c.hline(3, 28, 24, st[5])
    c.hline(3, 28, 28, st[0])
    c.vline(15, 24, 28, st[0])
    for bx0 in (3, 17):
        # Dark LED timer screen with glowing green/cyan status pips
        c.rect(bx0 + 1, 25, bx0 + 4, 26, gl[0])
        c.set(bx0 + 1, 25, R["green"][5])
        c.set(bx0 + 3, 25, gl[6])
        # Cycle selector dial
        c.set(bx0 + 5, 26, wh[6])
        # Protruding Blue/Yellow RF Dorm Card Reader & Coin-Slot Vault Box (bx0+7..bx0+10)
        c.rect(bx0 + 7, 24, bx0 + 10, 28, st[4])
        c.rect(bx0 + 7, 25, bx0 + 8, 27, bl[4])   # blue RF card tap pad
        c.set(bx0 + 7, 25, yl[5])                 # card chip icon pip
        c.vline(bx0 + 9, 25, 26, kr[0])           # vertical coin drop slot
        c.set(bx0 + 9, 27, st[1])                 # coin return recess

    # --- Lower Commercial Front-Load Washers (y=29..43) ---
    for bx0 in (3, 17):
        # Detergent dispenser drawer seam on top-left of washer
        c.rect(bx0, 29, bx0 + 4, 30, cw[4])
        c.hline(bx0 + 1, bx0 + 3, 30, cw[2])
        # Lower service filter flap at bottom-right
        c.rect(bx0 + 8, 41, bx0 + 10, 42, cw[3])
    draw_drum_door(8.5, 36.0, active_foam=True, accent=tl[5])
    draw_drum_door(22.5, 36.0, active_foam=True, accent=wh[6])
    # Recessed dark kickplate line
    c.hline(3, 14, 43, cw[2])
    c.hline(17, 28, 43, cw[2])

    # --- Top Props: Student Detergent Basket & Folded Laundry (y=1..9) ---
    # 1) Mint-teal plastic laundry caddy basket on left tower top (x=4..14, y=1..9)
    # Tall blue liquid detergent jug with yellow measuring cap (x=5..8, y=1..6)
    c.hline(6, 7, 1, yl[5])
    c.rrect(5, 2, 8, 6, bl[4], border=nv[0], cut=1)
    c.vline(6, 3, 5, bl[5])
    c.set(8, 3, bl[3])  # jug handle
    # Pink fabric softener bottle beside it (x=9..12, y=2..6)
    c.hline(10, 11, 2, wh[6])
    c.rect(9, 3, 12, 6, pk[4])
    c.vline(10, 3, 6, pk[5])
    # Perforated mint-teal plastic basket body (x=4..14, y=5..9)
    c.rrect(4, 5, 14, 9, tl[4], border=tl[0], cut=1)
    c.hline(5, 13, 5, tl[5])
    for hx in (6, 8, 10, 12):
        c.set(hx, 7, tl[1])  # basket vent holes

    # 2) Neatly folded pastel towels & dryer sheet box on right tower top (x=18..27, y=4..9)
    c.rrect(18, 6, 26, 9, bl[4], border=nv[0], cut=1)  # bottom folded blue towel
    c.hline(19, 25, 6, bl[5])
    c.rrect(19, 4, 25, 6, wh[6], border=cw[1], cut=1)  # top folded white towel
    c.hline(20, 24, 5, R["cream"][5])

    return c.im


# ==============================================================================
# 6. mc-ogv2-dorm-lobby-gate-locker.png (48x32, 3x2 tiles)
# ==============================================================================
def gen_dorm_lobby_gate_locker() -> Image.Image:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    gr = R["green"]
    og = R["orange"]
    bl = R["blue"]
    tl = R["teal"]
    cd = R["cedar"]
    wd = R["wood"]
    kr = R["kuro"]

    # --- Left: Dormitory Biometric Flap Turnstile / Speed-Gate (x=1..21, y=7..30) ---
    # Subtle dark rubber passage mat shadow between pedestals
    c.hline(2, 20, 30, kr[0])
    c.rect(7, 26, 15, 29, R["pavement"][1])
    c.hline(8, 14, 27, R["pavement"][2])

    # Retractable Tempered-Glass Flap Wings in Center Lane (x=8..14, y=15..25)
    # Left glass wing (x=8..10) & Right glass wing (x=12..14) with 1px center gap at x=11
    for wx0, wx1 in ((8, 10), (12, 14)):
        c.rrect(wx0, 15, wx1, 25, gl[5], border=gl[2], cut=1)
        c.hline(wx0, wx1, 15, wh[6])     # crisp top glass edge
        c.vline(wx0 + 1, 16, 24, gl[6])  # vertical glass gleam
        c.hline(wx0, wx1, 20, tl[4])     # safety etched band

    # Helper to draw Stainless Steel Turnstile Pedestal (left x=1..7, right x=15..21)
    def draw_pedestal(px0: int, px1: int, is_right: bool) -> None:
        # Base kickplate & 3/4 brushed stainless housing (y=11..29)
        c.rrect(px0, 11, px1, 29, st[4], border=st[0], cut=1)
        # 3/4 Top Brushed Stainless Deck (y=11..16)
        c.hline(px0 + 1, px1 - 1, 12, st[6])
        c.hline(px0 + 1, px1 - 1, 13, st[5])
        # Flush black-glass RFID / fingerprint biometric scanner pad on slanted front-top (y=14..16)
        c.rect(px0 + 1, 14, px1 - 1, 16, kr[1])
        c.hline(px0 + 2, px1 - 2, 15, tl[5])  # glowing cyan biometric scan ring
        c.set((px0 + px1) // 2, 15, wh[6])
        # Front curved stainless bullnose (y=17..27)
        c.vline(px0 + 1, 17, 27, st[6])
        c.vline(px0 + 2, 17, 27, st[5])
        c.vline(px1 - 1, 17, 27, st[2])
        # Dark recessed LED directional indicator panel (y=19..25)
        c.rect(px0 + 2, 19, px1 - 2, 25, kr[0])
        cx = (px0 + px1) // 2
        # Crisp glowing green entry arrow (downward/forward chevron, zero text)
        c.vline(cx, 20, 23, gr[5])
        c.set(cx - 1, 22, gr[5])
        c.set(cx + 1, 22, gr[5])
        c.set(cx, 24, gr[4])
        # Dark recessed stainless plinth (y=28..29)
        c.hline(px0 + 1, px1 - 1, 28, kr[1])

        # Upright biometric face-recognition terminal screen on right pedestal top (y=7..12)
        if is_right:
            c.vline(cx, 10, 12, st[3])
            c.rrect(cx - 2, 7, cx + 2, 10, kr[1], border=kr[0], cut=0)
            c.rect(cx - 1, 8, cx + 1, 9, gl[5])
            c.set(cx, 8, gr[5])  # green verified indicator dot

    draw_pedestal(1, 7, is_right=False)
    draw_pedestal(15, 21, is_right=True)

    # --- Right: Unmanned Orange-and-Grey Dorm Parcel Locker Bank (x=23..46, y=2..30) ---
    c.hline(23, 46, 30, kr[0])
    # Main steel cabinet body & dark recessed kickplate (x=23..46, y=2..29)
    c.rrect(23, 2, 46, 29, st[3], border=kr[0], cut=1)
    c.rect(24, 28, 45, 29, kr[1])

    # 3/4 Overhanging Steel Canopy Top (y=2..5) + Orange Brand Fascia Band (y=6..7)
    c.hline(24, 45, 3, st[6])
    c.hline(24, 45, 4, st[5])
    c.hline(24, 45, 5, st[4])
    c.rect(24, 6, 45, 7, og[4])
    c.hline(24, 45, 6, og[5])
    # Tiny CCTV security dome on header center (x=34..35, y=5..6)
    c.rect(34, 5, 35, 6, kr[1])
    c.set(34, 5, gl[6])

    # Inner locker grid frame (x=24..45, y=8..27)
    c.rect(24, 8, 45, 27, st[1])

    def locker_door(x0: int, y0: int, x1: int, y1: int, is_orange: bool) -> None:
        if is_orange:
            c.rect(x0, y0, x1, y1, og[3])
            c.hline(x0, x1, y0, og[5])
            c.vline(x0, y0, y1, og[4])
            c.hline(x0, x1, y1, og[2])
        else:
            c.rect(x0, y0, x1, y1, cw[4])
            c.hline(x0, x1, y0, wh[6])
            c.vline(x0, y0, y1, cw[5])
            c.hline(x0, x1, y1, cw[2])
        # Electronic latch indicator pip on right side of compartment door
        my = (y0 + y1) // 2
        c.set(x1 - 1, my, st[2] if not is_orange else wh[5])

    # Column 1 (Left, x=25..30): 4 stacked small/medium parcel doors
    locker_door(25, 8, 30, 12, is_orange=False)
    locker_door(25, 14, 30, 17, is_orange=True)
    locker_door(25, 19, 30, 22, is_orange=False)
    locker_door(25, 24, 30, 27, is_orange=False)

    # Column 2 (Center, x=32..37): Orange Touchscreen Kiosk Console + Lower Large Orange Locker
    # Kiosk console housing (y=8..17)
    c.rect(32, 8, 37, 17, og[4])
    c.hline(32, 37, 8, og[5])
    # Glowing blue/white touchscreen display (x=33..36, y=9..13)
    c.rect(33, 9, 36, 13, bl[4])
    c.hline(33, 36, 9, gl[6])
    c.rect(34, 10, 35, 11, wh[6])
    # QR/Barcode scanner window with red laser glint + keypad pips (y=14..16)
    c.rect(33, 15, 36, 16, kr[0])
    c.set(34, 15, R["red"][4])
    c.set(33, 14, wh[6])
    c.set(35, 14, wh[6])
    # Lower large parcel locker (y=19..27)
    locker_door(32, 19, 37, 27, is_orange=True)

    # Column 3 (Right, x=39..44): 3 mixed-height parcel doors
    locker_door(39, 8, 44, 12, is_orange=True)
    locker_door(39, 14, 44, 19, is_orange=False)
    locker_door(39, 21, 44, 27, is_orange=False)

    # Small delivered kraft cardboard parcel box waiting at bottom-right (x=41..47, y=24..30)
    c.rrect(41, 24, 47, 29, cd[4], border=wd[0], cut=0)
    c.hline(42, 46, 25, cd[5])  # 3/4 parcel top plane
    c.hline(43, 45, 25, wh[6])  # white packing tape strip
    c.vline(44, 26, 27, wh[5])
    c.rect(42, 26, 46, 28, cd[3])
    c.vline(42, 26, 28, cd[4])
    c.hline(41, 47, 30, kr[0])

    return c.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-ogv2-gym-vault-ballcage.png", (48, 32), gen_gym_vault_ballcage),
        ("mc-ogv2-gym-wall-pads-hoop.png", (48, 48), gen_gym_wall_pads_hoop),
        ("mc-ogv2-stage-podium-flag.png", (64, 48), gen_stage_podium_flag),
        ("mc-ogv2-clubroom-clutter-set.png", (48, 32), gen_clubroom_clutter_set),
        ("mc-ogv2-dorm-washer-tower.png", (32, 48), gen_dorm_washer_tower),
        ("mc-ogv2-dorm-lobby-gate-locker.png", (48, 32), gen_dorm_lobby_gate_locker),
    ]

    print(
        f"{'Sprite':<36} {'Dim':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Blk':>4} {'Status':<6} {'SHA256'}"
    )
    print("-" * 116)

    all_ok = True
    for filename, expected_dim, builder in specs:
        im = builder()
        assert im.size == expected_dim, f"{filename}: expected {expected_dim}, got {im.size}"
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            all_ok = False
        print(
            f"{filename:<36} {f'{rep.width}x{rep.height}':<8} {rep.opaque_pixels:>7} "
            f"{rep.unique_colors:>7} {rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>4} {status:<6} {rep.pixel_sha256}"
        )
        if rep.errors:
            for err in rep.errors:
                print(f"  ERROR: {err}")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
