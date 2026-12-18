import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class Canvas:
    def __init__(self, w=32, h=48):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.put(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            for x in range(int(x1), int(x2) + 1):
                self.put(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx, cy, rx, ry, color):
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.put(x, y, color)

    def poly(self, pts, fill=None, outline=None):
        ipts = [(int(round(x)), int(round(y))) for x, y in pts]
        self.draw.polygon(ipts, fill=fill, outline=outline)


def validate_sprite(img, expected_size=(32, 48)):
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
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-pineapple-deck-broom-bin (32x48)
# Two broad straw broom heads fan out of an open pineapple-shaped deck bin,
# whose ochre belly has deep diamond cuts across the front.
# ---------------------------------------------------------------------------
def draw_pineapple_deck_broom_bin():
    cv = Canvas(32, 48)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    yel = PAL["yellow"]
    ora = PAL["orange"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    straw = PAL["straw"]
    fol = PAL["foliage"]
    red = PAL["red"]

    # 1. Ground contact shadow
    cv.ellipse(15.5, 44.8, 10.5, 2.0, pave[0])
    cv.ellipse(15.5, 44.6, 8.2, 1.3, ink[0])

    # 2. Wooden base ring of the pineapple bin (y=41..44)
    for y in range(41, 45):
        hw = 8 if y < 44 else 6
        x1 = 16 - hw
        x2 = 15 + hw
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 44:
                cv.put(x, y, wood[0])
            elif x < 12:
                cv.put(x, y, wood[3])
            elif x < 18:
                cv.put(x, y, wood[2])
            else:
                cv.put(x, y, wood[1])

    # 3. Open top rim (back half) & dark open bin interior (y=17..24)
    # Back green pineapple calyx points around upper rim
    back_spikes = [(6, 17), (9, 16), (13, 16), (18, 16), (22, 16), (25, 17)]
    for sx, sy in back_spikes:
        cv.poly([(sx - 2, sy + 3), (sx, sy), (sx + 2, sy + 3)], fill=fol[2], outline=fol[0])
        cv.put(sx, sy + 1, fol[4])

    # Outer back wooden rim & dark interior cavity
    cv.ellipse(15.5, 21.0, 10.2, 3.6, wood[0])
    cv.ellipse(15.5, 21.0, 9.4, 3.0, wood[3])
    cv.ellipse(15.5, 21.2, 8.2, 2.4, dwood[0])
    cv.ellipse(15.2, 21.5, 6.8, 1.8, dwood[1])

    # 4. Helper to draw a broad fanned straw broom head in 3/4 top-down view
    def draw_fanned_broom(hx0, hy0, cx0, cy0, angle_deg, fan_len):
        ang = math.radians(angle_deg)
        # Unit axis up the broom and perpendicular across the fan
        ax_x = math.sin(ang)
        ax_y = -math.cos(ang)
        px_x = math.cos(ang)
        px_y = math.sin(ang)

        # Wooden handle/neck plunging into the open bin cavity
        steps_h = 14
        for i in range(steps_h + 1):
            t = i / steps_h
            bx = hx0 + (cx0 - hx0) * t
            by = hy0 + (cy0 - hy0) * t
            for u in (-2, -1, 0, 1, 2):
                wx = int(round(bx + px_x * u * 0.75))
                wy = int(round(by + px_y * u * 0.75))
                if u in (-2, 2):
                    col = wood[0]
                elif u == -1:
                    col = wood[5]
                elif u == 0:
                    col = wood[3]
                else:
                    col = wood[1]
                cv.put(wx, wy, col)

        # Scan bounding box for the broad straw fan
        mask = {}
        for y in range(1, 22):
            for x in range(0, 32):
                dx = x - cx0
                dy = y - cy0
                v = dx * ax_x + dy * ax_y
                u = dx * px_x + dy * px_y
                if -0.8 <= v <= fan_len + 1.8:
                    vt = max(0.0, min(1.0, v / fan_len))
                    hw = 2.6 + 4.7 * (vt ** 0.78)
                    # Top crest oval curve + slight tuft notches
                    notch = 0.45 if (int(round(u * 1.5)) % 4 == 0 and vt > 0.85) else 0.0
                    top_limit = fan_len + 1.35 * math.sqrt(max(0.0, 1.0 - (u / max(hw, 0.1)) ** 2)) - notch
                    if abs(u) <= hw and v <= top_limit:
                        mask[(x, y)] = (u, v, hw, top_limit)

        # Render straw pixels with distinct 3/4 top bristle plane and front fan strands
        for (x, y), (u, v, hw, top_limit) in mask.items():
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in mask:
                    is_border = True
                    break

            if is_border:
                cv.put(x, y, straw[0])
                continue

            # 3/4 top cut-bristle plane (upper ~28% of the broom head)
            in_top_plane = v >= (top_limit - 3.1)
            strand = int(round(u * 1.4))

            if in_top_plane:
                # Top cut plane of straw bristles lit from top-left
                if abs(v - (top_limit - 3.1)) < 0.65:
                    # Front ridge lip separating 3/4 top plane from front face
                    col = straw[5] if u < 1.5 else straw[4]
                else:
                    if (x + y) % 3 == 0:
                        col = straw[2] if u > 2.0 else straw[3]
                    elif u < -1.0:
                        col = straw[5]
                    elif u < 2.5:
                        col = straw[4]
                    else:
                        col = straw[3]
                cv.put(x, y, col)
            else:
                # Front face of fanned broom head with stitched twine bands
                vt = v / fan_len
                if 0.10 <= vt <= 0.19 or 0.29 <= vt <= 0.37:
                    # Twine stitching band cinching the straw
                    if int(round(u)) % 2 == 0:
                        col = red[4] if u < 0 else (red[3] if u < 2.5 else red[1])
                    else:
                        col = straw[1]
                elif vt < 0.10:
                    # Tightly bound straw collar base
                    col = straw[3] if u < 0 else (straw[2] if u < 1.8 else straw[1])
                else:
                    # Radiating straw bundle grooves
                    groove = (strand % 3 == 0)
                    if u < -2.2:
                        col = straw[3] if groove else straw[5]
                    elif u < 0.8:
                        col = straw[2] if groove else straw[4]
                    elif u < 3.2:
                        col = straw[1] if groove else straw[3]
                    else:
                        col = straw[1] if groove else straw[2]
                cv.put(x, y, col)

    # Left broad broom fanning out top-left, Right broad broom fanning out top-right
    draw_fanned_broom(12.8, 22.0, 10.2, 14.8, -22.0, 10.6)
    draw_fanned_broom(18.2, 22.4, 20.8, 15.6, 23.0, 10.4)

    # 5. Ochre pineapple-shaped bin belly with deep diamond cuts (y=23..42)
    belly_pixels = {}
    for y in range(23, 43):
        t = (y - 32.3) / 10.2
        hw = int(round(11.6 - 3.3 * (t * t)))
        x1 = 16 - hw
        x2 = 15 + hw
        for x in range(x1, x2 + 1):
            # Curve upper and lower edges slightly downward at center for 3/4 cylinder depth
            cx_norm = (x - 15.5) / max(hw, 1)
            sag = int(round(1.6 * (1.0 - cx_norm * cx_norm)))
            if y == 23 and sag == 2:
                pass
            belly_pixels[(x, y)] = (x1, x2, hw)

    # Add curved lower belly overhang at y=42..43 center
    for x in range(10, 22):
        belly_pixels[(x, 42)] = (8, 23, 8)
    for x in range(12, 20):
        belly_pixels[(x, 43)] = (12, 19, 4)

    for (x, y) in sorted(belly_pixels.keys()):
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
            if (nx, ny) not in belly_pixels and ny >= 24:
                is_outline = True
                break
        if is_outline:
            cv.put(x, y, yel[0])
            continue

        # Deep diagonal diamond cuts across the ochre belly (6x6 diamond lattice)
        m1 = (x + y) % 6
        m2 = (x - y + 60) % 6

        # Global top-left lighting across the curved pineapple belly
        gx = (x - 15.5) / 11.5  # -1 left .. +1 right
        gy = (y - 32.5) / 10.0  # -1 top .. +1 bottom

        if m1 == 0 or m2 == 0:
            # Deep carved diamond groove cuts
            if gx < -0.35 and gy < 0.2 and not (m1 == 0 and m2 == 0):
                cv.put(x, y, yel[1])
            else:
                cv.put(x, y, yel[0])
        else:
            # Raised 3D pineapple diamond scale inside each cut cell
            if m1 == 3 and m2 == 3:
                # Central pineapple scale pip/tuft
                col = ora[3] if gx < 0.25 else yel[1]
            else:
                # Local diamond facet bump + global barrel shading
                facet = (3 - m1) * 0.42 + (3 - m2) * 0.14
                light = facet - gx * 1.15 - gy * 0.55
                if light > 1.35:
                    col = yel[5]
                elif light > 0.65:
                    col = yel[4]
                elif light > -0.15:
                    col = yel[3]
                elif light > -0.85:
                    col = yel[2]
                else:
                    col = yel[1]
            cv.put(x, y, col)

    # 6. Front rim of the open pineapple bin overlapping the broom shafts (y=21..26)
    for x in range(6, 26):
        dx = (x - 15.5) / 9.8
        ry = int(round(22.0 + 2.1 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        cv.put(x, ry - 1, wood[0])
        rim_col = yel[4] if x < 13 else (yel[3] if x < 20 else yel[2])
        cv.put(x, ry, rim_col)
        cv.put(x, ry + 1, yel[0])

    # Sculpted green pineapple crown leaves curling over the front rim
    front_leaves = [(7, 22), (11, 23), (15, 24), (19, 23), (23, 22)]
    for lx, ly in front_leaves:
        cv.poly([(lx - 2, ly), (lx + 2, ly), (lx, ly + 3)], fill=fol[3], outline=fol[0])
        cv.put(lx - 1, ly + 1, fol[5] if lx < 17 else fol[4])
        cv.put(lx, ly + 1, fol[4] if lx < 19 else fol[3])
        cv.put(lx, ly + 2, fol[2])

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-galleon-book-press (32x48)
# A thick screw capped by a white triangular wooden sail bears down on a
# broad red book between two dark oak press boards.
# ---------------------------------------------------------------------------
def draw_galleon_book_press():
    cv = Canvas(32, 48)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    red = PAL["red"]
    cream = PAL["cream"]
    yel = PAL["yellow"]
    white = PAL["white"]

    # 1. Ground contact shadow
    cv.rect(3, 45, 28, 46, pave[0])
    cv.rect(5, 45, 26, 45, ink[0])
    cv.put(2, 45, pave[0])
    cv.put(29, 45, pave[0])

    # 2. Lower dark oak press board (feet + 3/4 top surface + thick front face)
    # Sturdy corner block feet (y=43..45)
    for fx1, fx2 in ((3, 7), (24, 28)):
        cv.rect(fx1, 43, fx2, 45, dwood[0])
        cv.rect(fx1 + 1, 43, fx2 - 1, 44, dwood[2] if fx1 < 10 else dwood[1])

    # 3/4 top surface of lower dark oak press board (x=2..29, y=35..40)
    cv.rect(2, 35, 29, 40, dwood[0])
    for y in range(36, 40):
        for x in range(3, 29):
            if y == 36 and x < 18:
                col = dwood[5]
            elif x < 12:
                col = dwood[4] if (x + y) % 5 != 0 else dwood[3]
            elif x < 22:
                col = dwood[3] if (x + y) % 4 != 0 else dwood[2]
            else:
                col = dwood[2]
            cv.put(x, y, col)
    cv.hline(3, 28, 40, dwood[4])  # Top-front bevel edge of bottom board

    # Front thickness face of lower dark oak press board (x=2..29, y=41..44)
    cv.rect(2, 41, 29, 44, dwood[0])
    for y in range(41, 44):
        for x in range(3, 29):
            if y == 43:
                col = dwood[1]
            elif x < 11:
                col = dwood[3]
            elif x < 22:
                col = dwood[2]
            else:
                col = dwood[1]
            cv.put(x, y, col)
    # Iron corner rivets on bottom press board
    for rx in (4, 27):
        cv.put(rx, 42, steel[4] if rx < 15 else steel[3])
        cv.put(rx + (1 if rx < 15 else -1), 42, steel[1])

    # 3. Broad red book squeezed on the lower press board (x=4..27, y=29..39)
    # 3/4 top plane of the broad red hardcover (peeking out around the upper board)
    cv.rect(4, 29, 27, 34, red[0])
    for y in range(30, 34):
        for x in range(5, 27):
            if x < 13:
                col = red[4] if y < 32 else red[5]
            elif x < 21:
                col = red[3]
            else:
                col = red[2]
            cv.put(x, y, col)
    # Gilded brass corner accents on the front corners of the red book cover
    cv.put(5, 33, yel[4])
    cv.put(6, 33, yel[3])
    cv.put(26, 33, yel[3])

    # Thick front face of the compressed broad red book (x=4..27, y=34..39)
    cv.rect(4, 34, 27, 39, red[0])
    # Broad red leather spine & cover wrap across x=5..20, compressed cream pages peeking on right x=21..26
    for y in range(34, 40):
        for x in range(5, 27):
            if y == 34:
                # Upper red hardcover board thickness
                cv.put(x, y, red[4] if x < 15 else (red[3] if x < 22 else red[2]))
            elif y == 39:
                # Lower red hardcover board thickness resting on bottom oak board
                cv.put(x, y, red[0] if x > 20 else red[1])
            else:
                if x <= 20:
                    # Rich crimson leather spine with raised vertical binding hubs & gold tooling
                    if x in (7, 11, 15, 19):
                        col = yel[3] if y == 35 else (red[5] if y == 36 else red[2])
                    elif y == 35:
                        col = red[4] if x < 14 else red[3]
                    elif y in (36, 37):
                        col = red[3] if x < 15 else red[2]
                    else:
                        col = red[1]
                    cv.put(x, y, col)
                else:
                    # Tightly compressed cream page block on the right side
                    if x == 26:
                        cv.put(x, y, cream[0])
                    else:
                        col = cream[4] if y % 2 == 1 else cream[2]
                        if x == 21:
                            col = cream[5] if y % 2 == 1 else cream[3]
                        cv.put(x, y, col)

    # Small red & gold bookmark ribbon draping over the bottom board lip
    cv.put(13, 39, red[3])
    cv.put(13, 40, red[4])
    cv.put(13, 41, yel[4])
    cv.put(14, 40, red[1])

    # 4. Upper dark oak press board bearing down on the red book (x=6..25, y=24..33)
    # 3/4 top surface (y=24..30)
    cv.rect(6, 24, 25, 30, dwood[0])
    for y in range(25, 30):
        for x in range(7, 25):
            if y == 25 and x < 18:
                col = dwood[5]
            elif x < 14:
                col = dwood[4] if (x + 2 * y) % 5 != 0 else dwood[3]
            elif x < 20:
                col = dwood[3]
            else:
                col = dwood[2]
            cv.put(x, y, col)
    # Cast shadow under central screw thrust collar on upper board top plane
    cv.rect(14, 27, 22, 29, dwood[1])
    cv.hline(7, 24, 30, dwood[4])  # Top-front bevel highlight

    # Front thickness face of upper dark oak press board (y=31..33)
    cv.rect(6, 31, 25, 33, dwood[0])
    for x in range(7, 25):
        cv.put(x, 31, dwood[3] if x < 14 else (dwood[2] if x < 20 else dwood[1]))
        cv.put(x, 32, dwood[2] if x < 12 else dwood[1])

    # 5. Two dark oak vertical side frame posts (left x=2..4, right x=27..29, y=18..37)
    for px1, px2, is_left in ((2, 4, True), (27, 29, False)):
        cv.rect(px1, 18, px2, 37, dwood[0])
        for y in range(19, 37):
            cv.put(px1 + 1, y, dwood[4] if is_left else dwood[2])
            if is_left:
                cv.put(px2, y, dwood[2] if y % 4 != 0 else dwood[1])
            else:
                cv.put(px1, y, dwood[3])

    # 6. Circular iron swivel thrust plate & thick central screw shaft (x=12..19)
    # Swivel thrust plate seated on upper dark oak board (x=10..21, y=26..28)
    cv.ellipse(15.5, 27.2, 5.6, 1.8, steel[0])
    cv.ellipse(15.5, 27.0, 4.6, 1.2, steel[3])
    cv.hline(12, 16, 26, steel[5])

    # Helper to draw helical threads on the 8px-wide thick screw (x=12..19)
    def draw_screw_segment(y_top, y_bot):
        for y in range(y_top, y_bot + 1):
            for x in range(12, 20):
                if x in (12, 19):
                    cv.put(x, y, steel[0])
                    continue
                # Diagonal helical screw thread pitch = 3 px
                phase = (x + y * 2) % 4
                if phase == 0:
                    # Deep thread trough
                    col = steel[1] if x < 16 else steel[0]
                elif phase == 1:
                    # Upper-lit thread crest
                    if x in (13, 14):
                        col = steel[6]
                    elif x in (15, 16):
                        col = steel[5]
                    else:
                        col = steel[3]
                elif phase == 2:
                    # Mid thread flank
                    col = steel[4] if x < 16 else steel[2]
                else:
                    col = steel[3] if x < 15 else steel[1]
                cv.put(x, y, col)

    # Lower exposed thick screw bearing down onto the upper board (y=20..26)
    draw_screw_segment(20, 26)

    # 7. Galleon-styled dark oak crossbeam bridge & central iron nut block (y=16..20)
    # 3/4 top surface of bridge beam (y=16..18, x=2..29)
    cv.rect(2, 16, 29, 20, dwood[0])
    # Stepped galleon rail finials at outer ends (x=2..5 and x=26..29 at y=15..16)
    cv.rect(2, 15, 5, 16, dwood[0])
    cv.hline(3, 4, 15, dwood[5])
    cv.rect(26, 15, 29, 16, dwood[0])
    cv.hline(27, 28, 15, dwood[3])

    for x in range(3, 29):
        cv.put(x, 16, dwood[5] if x < 15 else dwood[4])
        cv.put(x, 17, dwood[4] if x < 16 else dwood[3])
        cv.put(x, 18, dwood[3] if x < 18 else dwood[2])
        cv.put(x, 19, dwood[2] if x < 16 else dwood[1])

    # Central heavy iron nut collar set into the bridge (x=11..20, y=16..20)
    cv.rect(11, 16, 20, 20, steel[0])
    cv.hline(12, 19, 16, steel[5])
    cv.hline(12, 19, 17, steel[4])
    for x in range(12, 20):
        cv.put(x, 18, steel[4] if x < 15 else (steel[3] if x < 18 else steel[2]))
        cv.put(x, 19, steel[2] if x < 16 else steel[1])

    # Upper exposed thick screw neck above the bridge (y=14..16)
    draw_screw_segment(14, 16)

    # 8. Wooden sail boom & white triangular wooden sail capping the screw (y=1..14)
    # Wooden spar/boom mounted horizontally across the top of the screw (x=4..27, y=12..14)
    cv.rect(4, 12, 27, 14, wood[0])
    for x in range(5, 27):
        cv.put(x, 12, wood[6] if x < 15 else wood[5])
        cv.put(x, 13, wood[4] if x < 17 else wood[3])
    # Brass hub collar pinning the wooden sail boom to the screw top
    cv.rect(13, 12, 18, 14, yel[0])
    cv.hline(14, 17, 12, yel[4])
    cv.hline(14, 17, 13, yel[3])

    # White triangular wooden sail (y=1..12) with 3/4 top-left carved wooden thickness bevel
    for y in range(1, 13):
        t = (y - 1.0) / 11.0  # 0 at apex y=1, 1 at boom y=12
        # Slight billowing galleon-sail curve on the left (luff) and straight/curved leech on right
        billow = 1.4 * math.sin(t * math.pi)
        xl = int(round(14.5 - 9.5 * t - billow))
        xr = int(round(16.0 + 10.5 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 1:
                cv.put(x, y, white[0])
            elif x <= xl + 2:
                # 3/4 top-left carved wooden thickness bevel catching direct top-left light
                cv.put(x, y, white[6] if x == xl + 1 else white[5])
            elif x == xl + 3 and y >= 4:
                # Crisp bevel crease separating top-left edge plane from front sail face
                cv.put(x, y, white[2])
            else:
                # Curved painted white wooden planks across the triangular sail face
                span = max(1, xr - (xl + 3))
                rel = (x - (xl + 3)) / span
                if (x - 15) % 4 == 0:
                    # Subtle wooden plank seam
                    col = white[2] if rel < 0.6 else white[1]
                elif rel < 0.35:
                    col = white[5]
                elif rel < 0.70:
                    col = white[4]
                else:
                    col = white[3] if y < 8 else white[2]
                cv.put(x, y, col)

    # Small carved wooden finial cap at the sail peak (y=1..2)
    cv.put(15, 1, wood[0])
    cv.put(15, 2, wood[5])

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-shore-screw-pine (32x48)
# A low island tree stands on three exposed ochre prop roots, with two
# shaggy crowns of long green leaves leaning out on opposite sides.
# ---------------------------------------------------------------------------
def draw_shore_screw_pine():
    cv = Canvas(32, 48)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    yel = PAL["yellow"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    fol = PAL["foliage"]
    grn = PAL["green"]

    # 1. Ground contact shadow pads under the three prop roots (y=43..46)
    cv.ellipse(7.5, 44.5, 4.2, 1.4, pave[0])
    cv.ellipse(15.5, 45.2, 4.5, 1.4, pave[0])
    cv.ellipse(23.5, 44.5, 4.2, 1.4, pave[0])
    cv.hline(9, 22, 45, pave[0])
    cv.ellipse(7.5, 44.3, 2.5, 0.9, ink[0])
    cv.ellipse(15.5, 45.0, 2.6, 0.9, ink[0])
    cv.ellipse(23.5, 44.3, 2.5, 0.9, ink[0])

    # Helper to draw a curved quadratic tube with material outline & top-left lighting
    def draw_woody_limb(p0, p1, p2, r0, r2, ramp, ringed=False):
        steps = 28
        pts = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            rad = r0 + (r2 - r0) * t
            pts.append((bx, by, rad))

        limb_mask = {}
        for bx, by, rad in pts:
            ir = int(math.ceil(rad + 1.2))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    dist = math.hypot(dx, dy)
                    if dist <= rad:
                        px_i, py_i = int(round(bx + dx)), int(round(by + dy))
                        prev = limb_mask.get((px_i, py_i))
                        norm_x = dx / max(rad, 0.5)
                        if prev is None or dist < prev[0]:
                            limb_mask[(px_i, py_i)] = (dist, norm_x)

        # Outline pass using darkest shade of its own ramp
        all_coords = set(limb_mask.keys())
        for (x, y), (dist, norm_x) in limb_mask.items():
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in all_coords:
                    is_edge = True
                    break
            if is_edge:
                cv.put(x, y, ramp[0])
            else:
                ring_dark = ringed and ((y % 3) == 0)
                if norm_x < -0.25:
                    col = ramp[3] if ring_dark else ramp[4]
                elif norm_x < 0.30:
                    col = ramp[2] if ring_dark else ramp[3]
                else:
                    col = ramp[1] if ring_dark else ramp[2]
                cv.put(x, y, col)

    # 2. Forked low island trunk & branches leaning out on opposite sides (y=17..32)
    # Left leaning branch, Right leaning branch, and short ringed main trunk
    draw_woody_limb((15.2, 26.0), (11.5, 22.0), (8.2, 16.5), 2.1, 1.6, cedar, ringed=True)
    draw_woody_limb((16.2, 26.5), (20.0, 23.0), (23.2, 18.5), 2.1, 1.6, cedar, ringed=True)
    draw_woody_limb((15.6, 24.5), (15.5, 28.5), (15.6, 32.2), 2.5, 2.3, cedar, ringed=True)

    # 3. Three exposed ochre prop roots with clear open gaps between them (y=30..45)
    # Left ochre prop root: arches from trunk collar (14, 31) down-left to (7, 44)
    draw_woody_limb((14.2, 31.0), (10.0, 36.0), (7.2, 44.0), 1.9, 1.5, yel, ringed=False)
    # Right ochre prop root: arches from trunk collar (17.5, 31) down-right to (24, 44)
    draw_woody_limb((17.2, 31.0), (21.2, 36.0), (23.8, 44.0), 1.9, 1.5, yel, ringed=False)
    # Center-front ochre prop root: steps forward from (15.6, 31.8) straight down to (15.5, 45)
    draw_woody_limb((15.6, 31.8), (15.2, 38.0), (15.5, 44.8), 2.0, 1.5, yel, ringed=False)

    # Re-enforce crisp ochre highlights & bark lenticels on the 3 prop roots,
    # and ensure the air gaps between the 3 prop roots stay completely open
    for ry, lx, cx, rx in (
        (34, 12, 15, 19),
        (36, 10, 15, 21),
        (38, 9, 15, 22),
        (40, 8, 15, 23),
        (42, 7, 15, 23),
    ):
        cv.put(lx, ry, yel[4])
        cv.put(cx, ry, yel[4])
        cv.put(rx, ry, yel[3])

    # Dry straw-ochre dead thatch skirt tucked right under each crown hub
    for dx, dy in ((-2, 3), (0, 4), (2, 3)):
        cv.line(8, 16, 8 + dx, 16 + dy, straw[0])
        cv.put(8 + dx, 15 + dy, straw[2])
        cv.line(23, 18, 23 + dx, 18 + dy, straw[0])
        cv.put(23 + dx, 17 + dy, straw[2])

    # 4. Helper to draw a curved, pointed long Pandanus sword leaf blade
    def draw_sword_leaf(p0, p1, p2, w_base, tier):
        # tier 0: lower/back shadow skirt; tier 1: mid-crown arching blade; tier 2: 3/4 top rosette star
        steps = 22
        samples = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            rad = w_base * (1.0 - 0.85 * (t ** 1.25))
            samples.append((bx, by, rad, t))

        # Outline pass (foliage[0])
        blade_pts = []
        for bx, by, rad, t in samples:
            r_int = max(0, int(round(rad)))
            for dy in range(-r_int, r_int + 1):
                for dx in range(-r_int, r_int + 1):
                    if dx * dx + dy * dy <= (rad + 0.35) ** 2:
                        px_i, py_i = int(round(bx + dx)), int(round(by + dy))
                        cv.put(px_i, py_i, fol[0])
                        blade_pts.append((px_i, py_i, dx, dy, rad, t))

        # Sharp pointed leaf tip pixel
        tx, ty = int(round(p2[0])), int(round(p2[1]))
        cv.put(tx, ty, fol[0])

        # Inner blade fill & top-left ridge highlight
        for bx, by, rad, t in samples[:-1]:
            if t > 0.90:
                continue
            ix, iy = int(round(bx)), int(round(by))
            if tier == 0:
                cv.put(ix, iy, fol[2] if t < 0.6 else fol[1])
                if rad >= 1.0:
                    cv.put(ix, iy - 1, fol[3] if t < 0.5 else fol[2])
            elif tier == 1:
                cv.put(ix, iy, fol[3] if t < 0.7 else fol[2])
                cv.put(ix, iy - 1, fol[4] if bx < 22 else fol[3])
                if rad >= 1.2 and t < 0.55:
                    cv.put(ix - 1, iy - 1, fol[5] if bx < 18 else fol[4])
            else:
                # Bright 3/4 top rosette plane catching top-left sun
                main_c = fol[5] if (bx < 19 and t < 0.65) else fol[4]
                hi_c = fol[6] if (bx < 16 and t < 0.5) else (grn[4] if t < 0.55 else fol[5])
                cv.put(ix, iy, main_c)
                cv.put(ix, iy - 1, hi_c)
                if rad >= 1.1 and t < 0.5:
                    cv.put(ix - 1, iy, main_c)

    # 5. Two shaggy crowns of long green leaves leaning out on opposite sides
    # --- LEFT CROWN (hub around (8.5, 11.5), leaning out left/up-left) ---
    # Tier 0: Deep drooping lower skirt leaves (ending above y=26 so left root is clear)
    left_tier0 = [
        ((8.5, 13.5), (4.0, 18.0), (2.0, 25.0), 1.4),
        ((8.5, 13.5), (6.5, 19.5), (6.0, 26.0), 1.4),
        ((9.5, 13.5), (10.5, 19.0), (11.0, 25.0), 1.3),
        ((7.5, 11.5), (2.5, 13.0), (1.0, 19.0), 1.4),
        ((10.0, 11.5), (13.5, 14.0), (14.0, 19.0), 1.2),
    ]
    for p0, p1, p2, wb in left_tier0:
        draw_sword_leaf(p0, p1, p2, wb, tier=0)

    # Tier 1: Long shaggy mid-layer arching sword leaves fanning wide left & forward
    left_tier1 = [
        ((8.5, 11.5), (3.0, 8.5), (1.0, 13.0), 1.5),
        ((8.5, 12.0), (3.5, 14.0), (1.0, 22.0), 1.5),
        ((9.0, 12.5), (6.5, 16.0), (4.0, 23.0), 1.5),
        ((9.5, 12.5), (9.5, 16.5), (9.0, 23.0), 1.4),
        ((10.0, 11.5), (13.5, 10.5), (15.0, 14.0), 1.3),
        ((8.5, 10.5), (4.5, 5.0), (2.0, 7.0), 1.4),
        ((9.5, 10.5), (12.0, 5.5), (14.0, 8.0), 1.3),
    ]
    for p0, p1, p2, wb in left_tier1:
        draw_sword_leaf(p0, p1, p2, wb, tier=1)

    # Tier 2: 3/4 top spiral rosette star of upper blades (y=2..13)
    left_tier2 = [
        ((8.5, 10.5), (7.5, 4.5), (6.0, 2.0), 1.4),
        ((9.0, 10.5), (10.5, 4.5), (12.0, 3.0), 1.3),
        ((8.0, 11.0), (3.5, 7.0), (1.0, 9.0), 1.4),
        ((8.5, 11.5), (4.5, 11.5), (2.0, 16.0), 1.4),
        ((9.0, 11.5), (8.5, 14.5), (7.0, 19.0), 1.4),
        ((9.5, 11.0), (12.5, 8.5), (14.0, 11.0), 1.3),
    ]
    for p0, p1, p2, wb in left_tier2:
        draw_sword_leaf(p0, p1, p2, wb, tier=2)
    # Spiral rosette heart highlight on Left Crown
    cv.put(8, 10, fol[6])
    cv.put(9, 10, fol[5])
    cv.put(8, 11, fol[5])

    # --- RIGHT CROWN (hub around (22.5, 14.5), leaning out right/down-right) ---
    # Tier 0: Deep drooping lower skirt leaves (ending above y=29 so right root is clear)
    right_tier0 = [
        ((22.0, 16.0), (18.5, 20.5), (18.0, 26.0), 1.3),
        ((22.5, 16.5), (22.0, 22.0), (21.0, 28.0), 1.4),
        ((23.5, 16.5), (26.5, 21.5), (27.0, 28.0), 1.4),
        ((24.0, 15.5), (29.0, 18.5), (30.0, 25.0), 1.4),
        ((23.5, 14.0), (28.5, 13.5), (30.0, 18.0), 1.4),
    ]
    for p0, p1, p2, wb in right_tier0:
        draw_sword_leaf(p0, p1, p2, wb, tier=0)

    # Tier 1: Long shaggy mid-layer arching sword leaves fanning wide right & forward
    right_tier1 = [
        ((22.0, 14.5), (18.0, 13.5), (16.5, 17.5), 1.3),
        ((22.5, 15.0), (20.0, 18.5), (19.0, 24.0), 1.4),
        ((23.0, 15.5), (24.5, 19.5), (24.5, 26.0), 1.5),
        ((23.5, 15.0), (28.0, 16.5), (30.0, 22.0), 1.5),
        ((23.5, 14.0), (28.5, 10.5), (30.0, 14.0), 1.4),
        ((22.5, 13.5), (26.5, 7.5), (29.0, 9.5), 1.4),
        ((21.5, 13.5), (18.5, 8.5), (17.0, 11.0), 1.3),
    ]
    for p0, p1, p2, wb in right_tier1:
        draw_sword_leaf(p0, p1, p2, wb, tier=1)

    # Tier 2: 3/4 top spiral rosette star of upper blades (y=5..16)
    right_tier2 = [
        ((22.5, 13.5), (21.5, 7.5), (20.0, 5.0), 1.3),
        ((23.0, 13.5), (25.0, 7.5), (26.5, 6.0), 1.4),
        ((23.5, 14.0), (28.0, 10.0), (30.0, 12.0), 1.4),
        ((23.0, 14.5), (27.0, 14.5), (29.0, 19.0), 1.4),
        ((22.5, 14.5), (22.5, 17.5), (22.0, 22.0), 1.4),
        ((21.5, 14.0), (18.5, 11.5), (17.0, 14.0), 1.3),
    ]
    for p0, p1, p2, wb in right_tier2:
        draw_sword_leaf(p0, p1, p2, wb, tier=2)
    # Spiral rosette heart highlight on Right Crown
    cv.put(22, 13, fol[6])
    cv.put(23, 13, fol[5])
    cv.put(22, 14, fol[5])

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-pineapple-deck-broom-bin": draw_pineapple_deck_broom_bin(),
        "fa-galleon-book-press": draw_galleon_book_press(),
        "fa-shore-screw-pine": draw_shore_screw_pine(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 48))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()