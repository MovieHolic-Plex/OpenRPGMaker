import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE_HEX.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def pget(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0, y0, x1, y1, col):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0, x1, y, col):
        self.rect(x0, y, x1, y, col)

    def vline(self, x, y0, y1, col):
        self.rect(x, y0, x, y1, col)

    def line(self, x0, y0, x1, y1, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.pset(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_library_book_wheel():
    c = SpriteCanvas(48, 48)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under splayed feet and lower stretcher
    c.rect(4, 44, 15, 45, pave[0])
    c.rect(5, 45, 13, 46, ink[0])
    c.rect(32, 44, 43, 45, pave[0])
    c.rect(34, 45, 42, 46, ink[0])
    c.hline(16, 31, 42, pave[0])
    c.hline(18, 29, 43, ink[0])

    # 2. Rear central support column & horizontal stretcher tying the two splayed feet
    c.rect(21, 18, 26, 39, wood[0])
    c.rect(22, 19, 23, 38, dwood[4])
    c.rect(24, 19, 25, 38, dwood[2])

    # Lower horizontal stretcher beam (3/4 top plane + front face)
    c.rect(11, 38, 36, 41, wood[0])
    c.hline(12, 23, 39, wood[5])
    c.hline(24, 35, 39, wood[4])
    c.hline(12, 23, 40, wood[3])
    c.hline(24, 35, 40, wood[2])

    # Angled trestle struts down into the two splayed feet
    for i in range(6):
        # Left strut splaying outward
        lx = 16 - i
        ly = 34 + i
        c.rect(lx - 2, ly, lx + 2, ly + 2, wood[0])
        c.pset(lx - 1, ly + 1, wood[5])
        c.pset(lx, ly + 1, wood[4])
        c.pset(lx + 1, ly + 1, wood[3])

        # Right strut splaying outward
        rx = 31 + i
        ry = 34 + i
        c.rect(rx - 2, ry, rx + 2, ry + 2, wood[0])
        c.pset(rx - 1, ry + 1, wood[4])
        c.pset(rx, ry + 1, wood[3])
        c.pset(rx + 1, ry + 1, wood[2])

    # Two broad 3/4 splayed oak feet (left x=4..14, right x=33..43)
    # Left splayed foot: back heel -> broad 3/4 top deck flaring left -> front vertical face
    c.rect(7, 36, 14, 39, wood[0])
    c.rect(8, 37, 13, 38, wood[4])
    c.rect(5, 38, 13, 43, wood[0])
    c.rect(6, 39, 12, 41, wood[5])
    c.hline(6, 10, 39, wood[6])
    c.rect(4, 40, 12, 45, wood[0])
    c.hline(5, 11, 41, wood[6])
    c.pset(5, 41, cedar[5])
    c.hline(5, 11, 42, wood[5])
    c.hline(5, 10, 43, wood[4])
    c.pset(11, 43, wood[3])
    c.hline(5, 9, 44, wood[3])
    c.hline(10, 11, 44, wood[2])

    # Right splayed foot: mirrored geometry, shaded darker on right/bottom
    c.rect(33, 36, 40, 39, wood[0])
    c.rect(34, 37, 39, 38, wood[3])
    c.rect(34, 38, 42, 43, wood[0])
    c.rect(35, 39, 41, 41, wood[4])
    c.hline(35, 38, 39, wood[5])
    c.rect(35, 40, 43, 45, wood[0])
    c.hline(36, 40, 41, wood[5])
    c.hline(41, 42, 41, wood[4])
    c.hline(36, 42, 42, wood[4])
    c.hline(36, 39, 43, wood[3])
    c.hline(40, 42, 43, wood[2])
    c.hline(36, 38, 44, wood[2])
    c.hline(39, 42, 44, wood[1])

    # 3. Large Oak Wheel in 3/4 Top-Down (swept 3D oak drum + front rim + spokes + hub)
    cx = 23.5
    cy_back = 16.5
    cy_front = 21.0
    rx_out, ry_out_b, ry_out_f = 13.8, 10.2, 11.2
    rx_in, ry_in_b, ry_in_f = 9.6, 6.8, 7.5

    def in_ellipse(x, y, ecx, ecy, erx, ery):
        return ((x - ecx) / erx) ** 2 + ((y - ecy) / ery) ** 2 <= 1.0

    def in_swept_outer(x, y):
        for step in range(10):
            t = step / 9.0
            ecy = cy_back + t * (cy_front - cy_back)
            ery = ry_out_b + t * (ry_out_f - ry_out_b)
            if in_ellipse(x, y, cx, ecy, rx_out, ery):
                return True
        return False

    # Build mask of swept drum and clear window inside BOTH front and back inner holes
    drum_mask = {}
    for y in range(5, 35):
        for x in range(8, 40):
            inside_drum = in_swept_outer(x, y)
            through_hole = in_ellipse(x, y, cx, cy_front, rx_in, ry_in_f) and in_ellipse(
                x, y, cx, cy_back, rx_in, ry_in_b
            )
            if inside_drum and not through_hole:
                drum_mask[(x, y)] = True

    # Render wheel drum: top 3/4 cylindrical barrel, inner bottom rim thickness, and front rim face
    for (x, y) in drum_mask:
        is_border = any(
            (x + dx, y + dy) not in drum_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            c.pset(x, y, wood[0])
            continue

        in_front_outer = in_ellipse(x, y, cx, cy_front, rx_out, ry_out_f)
        in_front_inner = in_ellipse(x, y, cx, cy_front, rx_in, ry_in_f)

        if not in_front_outer:
            # Visible 3/4 top cylindrical barrel of the wheel
            if x < 18:
                col = cedar[5] if y < 11 else wood[6]
            elif x < 26:
                col = wood[6] if y < 10 else wood[5]
            elif x < 32:
                col = wood[5] if y < 11 else wood[4]
            else:
                col = wood[3]
            # Subtle coopered oak plank seam lines along top barrel
            if x in (15, 21, 27, 32):
                col = wood[4] if x < 24 else wood[2]
            c.pset(x, y, col)
        elif in_front_inner:
            # Inner bottom 3/4 curved rim thickness seen inside the wheel opening
            if x < 22:
                col = wood[4]
            elif x < 27:
                col = wood[3]
            else:
                col = wood[2]
            c.pset(x, y, col)
        else:
            # Front circular face of the oak wheel rim
            # Check if right along the upper front bevel between top barrel and front face
            above_is_barrel = not in_ellipse(x, y - 1, cx, cy_front, rx_out, ry_out_f)
            if above_is_barrel and y < 21:
                col = cedar[5] if x < 24 else wood[5]
            else:
                ang_score = (x - cx) * 0.7 + (y - cy_front) * 0.9
                if ang_score < -7:
                    col = wood[5]
                elif ang_score < 2:
                    col = wood[4]
                elif ang_score < 9:
                    col = wood[3]
                else:
                    col = wood[2]
            c.pset(x, y, col)

    # Rim joinery pegs on front wheel face
    for px_peg, py_peg in ((15, 13), (32, 13), (11, 21), (36, 21), (14, 28), (33, 28)):
        c.pset(px_peg, py_peg, yel[3] if px_peg < 24 else yel[2])

    # 6 Oak Spokes radiating from hub (clipped strictly to through-hole so outlines stay sharp)
    hole_pixels = {
        (x, y)
        for y in range(11, 30)
        for x in range(12, 36)
        if in_ellipse(x, y, cx, cy_front, rx_in + 0.4, ry_in_f + 0.4)
        and in_ellipse(x, y, cx, cy_back, rx_in + 0.4, ry_in_b + 0.4)
    }

    spoke_Core = set()
    spoke_Light = set()
    hub_cx, hub_cy = 23.5, 20.0
    for deg in (-90, -30, 30, 90, 150, -150):
        rad = math.radians(deg)
        ux, uy = math.cos(rad), math.sin(rad)
        for step in range(2, 24):
            r = step * 0.5
            sx = int(round(hub_cx + ux * r))
            sy = int(round(hub_cy + uy * r * 0.8))
            if (sx, sy) in hole_pixels:
                spoke_Core.add((sx, sy))
                spoke_Light.add((sx, sy))
            # Thicken spoke slightly by 1px
            if abs(ux) > 0.5:
                if (sx, sy + 1) in hole_pixels:
                    spoke_Core.add((sx, sy + 1))
            else:
                if (sx + 1, sy) in hole_pixels:
                    spoke_Core.add((sx + 1, sy))
                    spoke_Light.discard((sx + 1, sy))

    # Outline spokes with wood[0] inside hole
    for (sx, sy) in list(spoke_Core):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (sx + dx, sy + dy)
            if nb in hole_pixels and nb not in spoke_Core:
                c.pset(nb[0], nb[1], wood[0])
    for (sx, sy) in spoke_Core:
        c.pset(sx, sy, wood[5] if (sx, sy) in spoke_Light else wood[3])

    # Central Oak Hub & Brass Axle Cap (y=17..22, cleanly visible above the open book)
    c.rect(20, 18, 27, 21, wood[0])
    c.rect(21, 17, 26, 22, wood[0])
    c.rect(21, 18, 26, 21, wood[4])
    c.pset(21, 18, wood[6])
    c.pset(22, 18, wood[5])
    c.pset(26, 21, wood[2])
    # Brass axle cap
    c.rect(22, 18, 25, 21, yel[1])
    c.rect(22, 18, 24, 20, yel[3])
    c.pset(23, 19, yel[5])
    c.pset(24, 19, yel[4])
    c.pset(23, 20, yel[4])

    # 4. Broad Projecting Book Trays
    # Top tray sitting atop the 12 o'clock rim (x=15..32, y=2..8)
    c.rect(15, 2, 32, 8, wood[0])
    c.hline(16, 25, 3, cedar[5])
    c.hline(26, 31, 3, wood[5])
    c.rect(16, 4, 31, 5, wood[5])
    c.rect(17, 4, 24, 5, wood[6])
    c.hline(27, 31, 5, wood[4])
    # Raised front book-stop lip on top tray
    c.hline(16, 24, 6, cedar[5])
    c.hline(25, 31, 6, wood[5])
    c.hline(16, 24, 7, wood[3])
    c.hline(25, 31, 7, wood[2])

    # Left wing tray projecting outward from 9-10 o'clock rim (x=2..11, y=16..22)
    c.rect(7, 22, 10, 24, wood[0])
    c.hline(8, 9, 23, wood[3])
    c.rect(2, 16, 11, 22, wood[0])
    c.hline(3, 10, 17, cedar[5])
    c.rect(3, 18, 10, 19, wood[5])
    c.rect(3, 18, 7, 19, wood[6])
    c.hline(3, 9, 20, cedar[5])
    c.pset(10, 20, wood[5])
    c.hline(3, 8, 21, wood[4])
    c.hline(9, 10, 21, wood[3])

    # Right wing tray projecting outward from 2-3 o'clock rim (x=36..45, y=16..22)
    c.rect(37, 22, 40, 24, wood[0])
    c.hline(38, 39, 23, wood[2])
    c.rect(36, 16, 45, 22, wood[0])
    c.hline(37, 41, 17, wood[5])
    c.hline(42, 44, 17, wood[4])
    c.rect(37, 18, 44, 19, wood[4])
    c.rect(37, 18, 40, 18, wood[5])
    c.hline(37, 41, 20, wood[5])
    c.hline(42, 44, 20, wood[4])
    c.hline(37, 40, 21, wood[3])
    c.hline(41, 44, 21, wood[2])

    # 5. Main Front-Lower Reading Tray & Open Cream Volume Tilted Toward Viewer
    # Broad oak lectern tray (x=12..35, y=26..36)
    c.rect(12, 26, 35, 36, wood[0])
    # Exposed left & right tray cheeks flanking the open volume
    c.rect(13, 27, 14, 33, wood[5])
    c.pset(13, 27, cedar[5])
    c.rect(33, 27, 34, 33, wood[3])
    c.pset(33, 27, wood[4])
    # Front book-stop ledge across bottom of lectern tray (y=34..35)
    c.hline(13, 24, 34, cedar[5])
    c.hline(25, 34, 34, wood[5])
    c.hline(13, 23, 35, wood[3])
    c.hline(24, 34, 35, wood[2])
    c.pset(15, 35, yel[4])
    c.pset(32, 35, yel[3])

    # Open Cream Volume (x=14..33, y=23..33) tilted toward viewer
    # Dark leather book boards peeking 1px at left & right edges
    c.vline(14, 24, 33, wood[0])
    c.vline(15, 24, 32, wood[2])
    c.vline(33, 24, 33, wood[0])
    c.vline(32, 24, 32, wood[1])

    # Arched top page contour (dips 1px into central spine gutter at x=23..24)
    c.hline(16, 22, 23, cream[0])
    c.hline(25, 31, 23, cream[0])
    c.pset(15, 23, wood[0])
    c.pset(32, 23, wood[0])
    c.hline(23, 24, 24, cream[0])

    # Fill left page (x=16..23) & right page (x=24..31), y=24..31
    for py in range(24, 32):
        # Left page (lit strongly by top-left light)
        for px_b in range(16, 23):
            if px_b == 22:
                col = cream[4]
            elif py <= 28 and px_b <= 20:
                col = cream[6]
            else:
                col = cream[5]
            c.pset(px_b, py, col)

        # Central spine crease (x=23..24)
        if py >= 25:
            c.pset(23, py, cream[1] if py > 29 else cream[2])
            c.pset(24, py, cream[3] if py < 29 else cream[2])

        # Right page (slightly shaded side, subtle arch roll highlight near x=26..28)
        for px_b in range(25, 32):
            if px_b in (26, 27, 28) and py <= 26:
                col = cream[6]
            elif px_b <= 29:
                col = cream[5] if py <= 29 else cream[4]
            else:
                col = cream[4] if py <= 28 else cream[3]
            c.pset(px_b, py, col)

    # Subtle cream-on-cream folio text block hints (keeps volume recognizably cream & open)
    for ty in (26, 28, 30):
        c.hline(17, 21, ty, cream[3])
        c.pset(19, ty, cream[5])
        c.hline(26, 30, ty, cream[3])
        c.pset(28, ty, cream[4])

    # Bottom page-block thickness resting on the lectern book-stop ledge (y=32..33)
    c.hline(16, 22, 32, cream[3])
    c.hline(23, 24, 32, cream[1])
    c.hline(25, 31, 32, cream[2])
    c.hline(15, 32, 33, cream[0])

    return c.img


def draw_folio_cart():
    c = SpriteCanvas(32, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    cream = PAL["cream"]
    yel = PAL["yellow"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under trolley and casters
    c.rect(4, 28, 27, 29, pave[0])
    c.rect(5, 29, 10, 30, ink[0])
    c.rect(21, 29, 26, 30, ink[0])
    c.hline(11, 20, 29, ink[0])

    # Subtle peek of rear caster wheels behind lower deck
    c.rect(8, 25, 10, 26, kuro[0])
    c.pset(9, 25, kuro[1])
    c.rect(21, 25, 23, 26, kuro[0])
    c.pset(22, 25, kuro[1])

    # 2. Two prominent dark caster wheels visible below the front rail (y=25..29)
    for wx in (6, 22):
        # Swivel fork collar at y=25
        c.hline(wx, wx + 3, 25, kuro[0])
        c.pset(wx + 1, 25, kuro[4])
        c.pset(wx + 2, 25, kuro[3])
        # Dark wheel body y=26..29
        c.rect(wx, 26, wx + 3, 28, kuro[0])
        c.pset(wx + 1, 26, kuro[3])
        c.pset(wx + 2, 26, kuro[2])
        c.pset(wx + 1, 27, kuro[4])  # Axle rivet glint
        c.pset(wx + 2, 27, kuro[1])
        c.pset(wx + 1, 28, kuro[2])
        c.pset(wx + 2, 28, kuro[1])
        c.hline(wx + 1, wx + 2, 29, kuro[0])

    # 3. Lower Tier Interior & Lower Blue Folios (x=5..26, y=16..22)
    c.rect(5, 16, 26, 22, dwood[0])
    c.rect(6, 17, 25, 18, dwood[1])
    c.rect(6, 19, 25, 21, wood[3])
    c.hline(21, 25, 20, wood[4])

    # Leaning blue/navy folios tucked on the lower shelf (left-center x=6..16)
    # Upright lower folio 1 (x=6..8)
    c.rect(6, 17, 8, 21, blue[2])
    c.vline(6, 17, 21, blue[4])
    c.pset(7, 17, cream[5])
    c.vline(8, 17, 21, blue[0])
    # Upright lower folio 2 (x=9..11)
    c.rect(9, 17, 11, 21, navy[2])
    c.vline(9, 17, 21, navy[4])
    c.pset(10, 17, cream[4])
    c.vline(11, 17, 21, navy[0])
    # Leaning lower folio 3 (x=12..16)
    for dy in range(5):
        ly = 17 + dy
        lx = 12 + dy // 2
        c.pset(lx, ly, blue[4])
        c.pset(lx + 1, ly, blue[3])
        c.pset(lx + 2, ly, blue[1])
        c.pset(lx + 3, ly, blue[0])
    c.pset(13, 17, cream[5])

    # Flat-stacked blue folio lying horizontally on right of lower shelf (x=18..24, y=18..21)
    c.rect(18, 18, 24, 21, navy[0])
    c.hline(19, 23, 19, blue[4])
    c.hline(19, 23, 20, cream[5])
    c.pset(23, 20, cream[4])
    c.hline(19, 23, 21, blue[2])

    # Lower Front Oak Rail (x=5..26, y=22..24 — directly above the two caster wheels)
    c.hline(5, 18, 22, wood[6])
    c.hline(19, 26, 22, wood[5])
    c.hline(5, 17, 23, wood[4])
    c.hline(18, 26, 23, wood[3])
    c.pset(6, 23, yel[3])
    c.pset(25, 23, yel[2])
    c.hline(5, 26, 24, wood[0])

    # 4. Upper Tier Shelf Bed & Back Retaining Rail (x=5..26, y=8..13)
    c.hline(5, 26, 8, wood[0])
    c.hline(6, 25, 9, wood[4])
    c.rect(6, 10, 25, 11, dwood[2])
    c.rect(6, 12, 25, 13, wood[4])
    c.hline(22, 25, 12, wood[5])

    # 5. Leaning Blue Folios on Upper Tier (between x=6 and x=25, above upper rail y=14)
    # Folio 1: upright blue folio (x=6..8, y=3..13)
    c.hline(6, 8, 3, blue[0])
    for py in (4, 5):
        c.pset(6, py, blue[3])
        c.pset(7, py, cream[5])
        c.pset(8, py, blue[2])
    c.pset(6, 6, blue[5])
    c.pset(7, 6, blue[4])
    c.pset(8, 6, blue[2])
    for py in range(7, 14):
        c.pset(6, py, blue[4])
        c.pset(7, py, blue[3])
        c.pset(8, py, blue[1])
    for py in (8, 11):
        c.pset(6, py, yel[4])
        c.pset(7, py, yel[3])

    # Folio 2: taller upright navy folio (x=9..11, y=2..13)
    c.hline(9, 11, 2, navy[0])
    c.pset(9, 3, navy[0])
    c.pset(10, 3, cream[6])
    c.pset(11, 3, navy[0])
    c.pset(9, 4, navy[4])
    c.pset(10, 4, cream[5])
    c.pset(11, 4, navy[2])
    c.pset(9, 5, navy[5])
    c.pset(10, 5, navy[4])
    c.pset(11, 5, navy[2])
    for py in range(6, 14):
        c.pset(9, py, navy[4])
        c.pset(10, py, navy[3])
        c.pset(11, py, navy[1])
    c.pset(10, 7, cream[6])
    c.pset(10, 8, cream[4])

    # Folio 3: upright sky-accented blue folio (x=12..14, y=3..13)
    c.hline(12, 14, 3, blue[0])
    for py in (4, 5):
        c.pset(12, py, blue[4])
        c.pset(13, py, cream[6])
        c.pset(14, py, blue[0])
    c.pset(12, 6, blue[5])
    c.pset(13, 6, blue[4])
    c.pset(14, 6, blue[0])
    for py in range(7, 14):
        c.pset(12, py, blue[5] if py < 10 else blue[4])
        c.pset(13, py, blue[3])
        c.pset(14, py, blue[0])
    for py in (8, 12):
        c.pset(12, py, yel[4])
        c.pset(13, py, yel[3])

    # Folio 4: diagonally leaning navy folio (top x=15..17 -> bottom x=18..20, y=4..13)
    c.hline(15, 17, 4, navy[0])
    c.pset(15, 5, navy[4])
    c.pset(16, 5, cream[5])
    c.pset(17, 5, navy[0])
    c.pset(15, 6, navy[5])
    c.pset(16, 6, navy[4])
    c.pset(17, 6, navy[1])
    for py in range(7, 14):
        sx = 15 + (py - 4) // 3
        for fill_x in range(15, sx):
            c.pset(fill_x, py, dwood[1])
        c.pset(sx, py, navy[4])
        c.pset(sx + 1, py, navy[3])
        c.pset(sx + 2, py, navy[0])
        if py == 9:
            c.pset(sx, py, yel[4])
            c.pset(sx + 1, py, yel[3])

    # Folio 5: diagonally leaning blue folio showing spine + tilted front cover (y=4..13)
    c.hline(18, 21, 4, blue[0])
    c.pset(18, 5, blue[4])
    c.pset(19, 5, cream[6])
    c.pset(20, 5, cream[5])
    c.pset(21, 5, blue[3])
    c.pset(22, 5, blue[0])
    c.pset(18, 6, blue[5])
    c.pset(19, 6, blue[4])
    c.pset(20, 6, cream[4])
    c.pset(21, 6, blue[3])
    c.pset(22, 6, blue[0])
    for py in range(7, 14):
        sx = 18 + (py - 4) // 3
        c.pset(sx, py, yel[4] if py in (8, 11) else blue[5])
        c.pset(sx + 1, py, yel[3] if py in (8, 11) else blue[4])
        c.pset(sx + 2, py, blue[2])
        c.pset(sx + 3, py, yel[3] if py == 9 else blue[3])
        if sx + 4 <= 25:
            c.pset(sx + 4, py, blue[0])

    # Upper Front Oak Rail (x=5..26, y=14..16)
    c.hline(5, 16, 14, cedar[5])
    c.hline(17, 26, 14, wood[5])
    c.hline(5, 16, 15, wood[4])
    c.hline(17, 26, 15, wood[3])
    c.hline(5, 26, 16, wood[0])

    # 6. Raised End Handles in 3/4 Top-Down (Left x=1..5, Right x=26..30)
    # Left raised end gable & top push-handle bar (y=4..24)
    c.rect(1, 4, 5, 24, wood[0])
    # 3/4 angled handle bar at top (y=4..7)
    c.hline(2, 4, 4, wood[0])
    c.hline(2, 4, 5, cedar[6])
    c.pset(4, 5, wood[6])
    c.hline(2, 4, 6, wood[6])
    c.pset(2, 6, wood[5])
    c.hline(2, 4, 7, wood[0])
    # Open handle grab-slot at x=3, y=8..10 between back post (x=2) and front post (x=4)
    for py in range(8, 11):
        c.pset(2, py, wood[4])
        c.pset(3, py, TRANSPARENT)
        c.pset(4, py, wood[6])
    c.hline(2, 4, 11, wood[0])
    c.pset(2, 11, wood[5])
    c.pset(4, 11, wood[6])
    # Solid lower oak end-panel (y=12..23)
    for py in range(12, 24):
        c.pset(2, py, wood[4])
        c.pset(3, py, wood[5])
        c.pset(4, py, cedar[5] if py in (14, 22) else wood[6])

    # Right raised end gable & top push-handle bar (x=26..30, y=4..24)
    c.rect(26, 4, 30, 24, wood[0])
    c.hline(27, 29, 4, wood[0])
    c.hline(27, 29, 5, wood[6])
    c.pset(29, 5, wood[5])
    c.hline(27, 29, 6, wood[5])
    c.pset(29, 6, wood[4])
    c.hline(27, 29, 7, wood[0])
    # Open handle grab-slot at x=28, y=8..10
    for py in range(8, 11):
        c.pset(27, py, wood[3])
        c.pset(28, py, TRANSPARENT)
        c.pset(29, py, wood[5])
    c.hline(27, 29, 11, wood[0])
    c.pset(27, 11, wood[3])
    c.pset(29, 11, wood[5])
    # Solid lower oak end-panel (y=12..23)
    for py in range(12, 24):
        c.pset(27, py, wood[3])
        c.pset(28, py, wood[3])
        c.pset(29, py, wood[5] if py in (14, 22) else wood[4])

    return c.img


def draw_card_catalog():
    c = SpriteCanvas(32, 48)
    oak = PAL["floorwood"]
    cha = PAL["cha"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under cabinet feet & pulled-out lower-right drawer
    c.rect(4, 44, 27, 45, pave[0])
    c.rect(5, 44, 10, 45, ink[0])
    c.rect(22, 44, 26, 45, ink[0])
    # Extended contact shadow under pulled-out drawer (x=16..26, y=45..47)
    c.rect(16, 45, 26, 46, pave[0])
    c.rect(17, 46, 25, 46, ink[0])
    c.hline(17, 25, 47, pave[0])
    c.hline(19, 23, 47, ink[0])

    # 2. Projecting Flat Cornice (x=2..29, y=1..14; overhangs body x=4..27 by 2px per side)
    c.rect(2, 1, 29, 14, oak[0])
    # Flat 3/4 top plane (y=2..12: 11px deep clear top plane)
    c.hline(3, 18, 2, cha[7])
    c.hline(19, 28, 2, oak[5])
    for py in range(3, 12):
        for px_c in range(3, 29):
            if px_c in (3, 4) or py == 3:
                col = oak[5]
            elif px_c in (27, 28) or py == 11:
                col = oak[4]
            else:
                # Subtle diagonal honey-oak top-plane lighting & grain
                diag = (px_c - 5) + (py - 4) * 2
                if diag < 14:
                    col = oak[5]
                elif diag < 28:
                    col = oak[4]
                else:
                    col = oak[3]
                if py in (6, 9) and (px_c + py) % 7 == 0:
                    col = oak[3]
            c.pset(px_c, py, col)
    # Sharp front cornice top edge highlight (y=12) + front fascia & molding (y=13..14)
    c.hline(3, 17, 12, cha[7])
    c.hline(18, 28, 12, oak[5])
    c.hline(3, 16, 13, oak[4])
    c.hline(17, 28, 13, oak[3])
    c.hline(3, 16, 14, oak[2])
    c.hline(17, 28, 14, oak[1])
    c.pset(2, 14, TRANSPARENT)
    c.pset(29, 14, TRANSPARENT)
    c.pset(3, 14, oak[0])
    c.pset(28, 14, oak[0])

    # 3. Tall Honey-Oak Cabinet Body & Corner Feet (x=4..27, y=15..44)
    c.rect(4, 15, 27, 43, oak[0])
    # Under-cornice overhang drop shadow at y=15
    c.hline(5, 26, 15, oak[1])

    # Cabinet stiles and horizontal rails
    for py in range(16, 43):
        c.pset(5, py, oak[5] if py < 28 else oak[4])
        c.pset(15, py, oak[4])
        c.pset(16, py, oak[3])
        c.pset(26, py, oak[2])

    for ry in (24, 33, 42):
        c.hline(5, 15, ry, oak[4])
        c.hline(16, 26, ry, oak[3])

    # Cabinet base bracket feet (left x=4..8, right x=23..27 down to y=44)
    c.rect(4, 42, 8, 44, oak[0])
    c.hline(5, 7, 42, oak[4])
    c.hline(5, 7, 43, oak[3])
    c.rect(23, 42, 27, 44, oak[0])
    c.hline(24, 26, 42, oak[3])
    c.hline(24, 26, 43, oak[2])
    # Recessed kick-plate shadow in center (x=9..22, y=43..44)
    c.hline(9, 22, 43, oak[0])
    c.hline(9, 16, 44, ink[0])

    # Helper for a 9x8 square drawer front with brass label frame, cream tag, and brass pull
    def draw_drawer_front(x0, y0, is_right_col, protruding=False):
        for dy in range(8):
            for dx in range(9):
                px_d, py_d = x0 + dx, y0 + dy
                if protruding and py_d >= 43 and dx in (0, 8):
                    c.pset(px_d, py_d, oak[0])
                    continue
                if dy == 7:
                    col = oak[0]
                elif dx == 8:
                    col = oak[0] if protruding else oak[1]
                elif dy == 0:
                    col = cha[7] if (dx == 0 and not is_right_col) else oak[5]
                elif dx == 0:
                    col = oak[4] if is_right_col else oak[5]
                else:
                    col = oak[3] if (dx >= 5 and dy >= 4) or (is_right_col and dx >= 6) else oak[4]
                c.pset(px_d, py_d, col)

        # Brass label holder (5x3) + small blank cream label tag inside
        c.rect(x0 + 2, y0 + 1, x0 + 6, y0 + 3, yel[2])
        c.hline(x0 + 2, x0 + 5, y0 + 1, yel[3])
        c.pset(x0 + 2, y0 + 1, yel[4])
        c.hline(x0 + 3, x0 + 5, y0 + 2, cream[5])
        c.pset(x0 + 3, y0 + 2, cream[6])

        # Brass drawer pull knob below label holder
        c.pset(x0 + 3, y0 + 5, yel[4])
        c.pset(x0 + 4, y0 + 5, yel[5])
        c.pset(x0 + 5, y0 + 5, yel[2])
        c.pset(x0 + 4, y0 + 6, oak[1])

    # 4. Five Closed Square Drawer Fronts (2 columns x 3 rows)
    draw_drawer_front(6, 16, is_right_col=False)
    draw_drawer_front(17, 16, is_right_col=True)
    draw_drawer_front(6, 25, is_right_col=False)
    draw_drawer_front(17, 25, is_right_col=True)
    draw_drawer_front(6, 34, is_right_col=False)

    # 5. Sixth Drawer (Lower-Right, x=17..25) Pulled Out Forward to Reveal Blank Cream Cards
    # Ambient shadow cast onto center cabinet stile (x=16) by protruding drawer box
    c.vline(16, 35, 42, oak[1])
    c.vline(16, 39, 43, oak[0])

    # Deep cabinet slot shadow at back of open drawer aperture (y=34)
    c.hline(17, 25, 34, dwood[0])

    # Honey-oak side rails of the pulled-out drawer box (x=17 and x=25, y=34..38)
    for py in range(34, 39):
        c.pset(17, py, oak[4] if py == 34 else oak[5])
        c.pset(25, py, oak[3] if py == 34 else oak[4])

    # Tightly packed rows of blank cream cards inside the open drawer (x=18..24, y=34..38)
    # Row 1 (rear card pack edge + left tab bump)
    c.hline(18, 23, 34, cream[5])
    c.hline(18, 20, 34, cream[6])
    c.hline(18, 24, 35, cream[2])
    c.hline(19, 20, 35, cream[6])

    # Row 2 (middle card pack edge + right tab bump)
    c.hline(18, 23, 36, cream[6])
    c.pset(24, 36, cream[4])
    c.hline(18, 24, 37, cream[2])
    c.hline(21, 22, 37, cream[6])

    # Row 3 (frontmost blank cream cards sitting right behind the pulled-out drawer front)
    c.hline(18, 22, 38, cream[6])
    c.hline(23, 24, 38, cream[5])

    # Pulled-out lower-right square drawer front shifted forward by 5px to y=39..46
    draw_drawer_front(17, 39, is_right_col=True, protruding=True)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-book-wheel", (48, 48), draw_library_book_wheel()),
        ("fa-folio-cart", (32, 32), draw_folio_cart()),
        ("fa-card-catalog", (32, 48), draw_card_catalog()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()