import math
import os
import random
import sys
from PIL import Image


PALETTE = {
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set_px(self, x, y, hex_color):
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b = hex_to_rgb(hex_color)
            self.px[x, y] = (r, g, b, 255)

    def rect(self, x0, y0, x1, y1, hex_color):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set_px(x, y, hex_color)

    def hline(self, x0, x1, y, hex_color):
        for x in range(x0, x1 + 1):
            self.set_px(x, y, hex_color)

    def vline(self, x, y0, y1, hex_color):
        for y in range(y0, y1 + 1):
            self.set_px(x, y, hex_color)

    def ellipse(self, cx, cy, rx, ry, hex_color):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set_px(x, y, hex_color)


def clean_spurs(mask, w, h):
    cleaned = [row[:] for row in mask]
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            nbrs = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
                    nbrs += 1
            if nbrs <= 1:
                cleaned[y][x] = False
    return cleaned


def is_boundary(mask, x, y, w, h):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


# ---------------------------------------------------------------------------
# Sprite 1: fa-harbor-paddle-fan-headboard (48x32)
# ---------------------------------------------------------------------------
def draw_paddle_blade(canvas, base_x, base_y, angle_deg, s_max):
    cha = PALETTE["cha"]
    straw = PALETTE["straw"]
    rad = math.radians(angle_deg)
    ux = math.sin(rad)
    uy = -math.cos(rad)
    vx = math.cos(rad)
    vy = math.sin(rad)

    w, h = canvas.w, canvas.h
    mask = [[False] * w for _ in range(h)]
    coords_st = {}

    def half_width(s):
        if s < 0.0 or s > s_max:
            return -1.0
        if s < 3.0:
            return 1.55
        if s < 5.6:
            frac = (s - 3.0) / 2.6
            return 1.55 + frac * 2.85
        if s <= s_max - 2.6:
            return 4.45
        rem = (s_max - s) / 2.6
        return 4.45 * math.sqrt(max(0.0, 1.0 - (1.0 - rem) ** 2))

    for y in range(h):
        for x in range(w):
            dx = x - base_x
            dy = y - base_y
            s = dx * ux + dy * uy
            t = dx * vx + dy * vy
            hw = half_width(s)
            if hw >= 0.0 and abs(t) <= hw:
                mask[y][x] = True
                coords_st[(x, y)] = (s, t, hw)

    mask = clean_spurs(mask, w, h)

    # Normal lighting along perpendicular & tip direction (top-left light: -0.7, -0.7)
    v_dot_light = vx * (-0.707) + vy * (-0.707)
    u_dot_light = ux * (-0.707) + uy * (-0.707)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            s, t, hw = coords_st[(x, y)]
            in_collar = 2.8 <= s <= 4.3
            if is_boundary(mask, x, y, w, h):
                canvas.set_px(x, y, straw[0] if in_collar else cha[0])
                continue

            norm_t = t / max(1.0, hw)
            lit = norm_t * v_dot_light + (s / s_max - 0.4) * 0.35 * u_dot_light

            if in_collar:
                if lit > 0.15:
                    canvas.set_px(x, y, straw[5])
                elif lit > -0.15:
                    canvas.set_px(x, y, straw[4])
                else:
                    canvas.set_px(x, y, straw[2])
                continue

            # Central sculpted paddle ridge
            if 5.2 <= s <= s_max - 1.8 and abs(t) <= 0.78:
                if (t * v_dot_light) >= -0.05:
                    canvas.set_px(x, y, cha[7])
                else:
                    canvas.set_px(x, y, cha[3])
                continue

            if lit > 0.42:
                canvas.set_px(x, y, cha[6])
            elif lit > 0.08:
                canvas.set_px(x, y, cha[5])
            elif lit > -0.22:
                canvas.set_px(x, y, cha[4])
            else:
                canvas.set_px(x, y, cha[2])


def build_paddle_fan_headboard():
    c = PixelCanvas(48, 32)
    cha = PALETTE["cha"]
    cream = PALETTE["cream"]
    blue = PALETTE["blue"]
    pave = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under bed
    c.hline(6, 41, 30, pave[1])
    c.hline(7, 40, 29, pave[0])
    c.hline(10, 37, 30, pave[0])
    c.set_px(5, 30, pave[1])
    c.set_px(42, 30, pave[1])

    # 2. Three broad fanning teak paddle blades above headboard
    draw_paddle_blade(c, 18.2, 14.8, -51.0, 16.0)
    draw_paddle_blade(c, 28.8, 14.8, 51.0, 16.0)
    draw_paddle_blade(c, 23.5, 14.0, 0.0, 13.2)

    # 3. Short teak headboard arch & side posts
    # Arched rail behind pillow
    c.rect(9, 13, 38, 17, cha[3])
    c.hline(10, 37, 12, cha[0])
    c.hline(11, 25, 13, cha[6])
    c.hline(26, 36, 13, cha[5])
    c.hline(10, 37, 14, cha[4])

    # Headboard posts (left x=6..9, right x=38..41, y=10..18)
    for px0, lit_bias in ((6, True), (38, False)):
        c.rect(px0, 11, px0 + 3, 18, cha[0])
        c.hline(px0 + 1, px0 + 2, 10, cha[0])
        # Finial cap
        c.set_px(px0 + 1, 11, cha[7] if lit_bias else cha[6])
        c.set_px(px0 + 2, 11, cha[5] if lit_bias else cha[4])
        c.set_px(px0 + 1, 12, cha[6] if lit_bias else cha[5])
        c.set_px(px0 + 2, 12, cha[4] if lit_bias else cha[3])
        # Post shaft
        for py in range(13, 18):
            c.set_px(px0 + 1, py, cha[5] if lit_bias else cha[4])
            c.set_px(px0 + 2, py, cha[3] if lit_bias else cha[2])

    # 4. Teak bed side rails (3/4 top plane visible flanking the mattress)
    for y in range(16, 23):
        # Left side rail
        c.set_px(7, y, cha[0])
        c.set_px(8, y, cha[6])
        c.set_px(9, y, cha[4])
        # Right side rail
        c.set_px(38, y, cha[4])
        c.set_px(39, y, cha[2])
        c.set_px(40, y, cha[0])

    # 5. Blue quilt on bed top plane (y=17..23, x=9..38), tucked behind footboard
    c.hline(10, 37, 16, blue[0])
    # Folded upper quilt turnover cuff right below pillow
    c.hline(10, 26, 17, blue[5])
    c.hline(27, 37, 17, blue[4])
    c.hline(10, 37, 18, blue[2])

    # Main quilted top plane (y=19..23)
    for y in range(19, 24):
        c.set_px(9, y, blue[0])
        c.set_px(38, y, blue[0])
        for x in range(10, 38):
            if y == 23:
                # Tucked shadow crease right behind footboard
                c.set_px(x, y, blue[1] if x > 22 else blue[2])
            else:
                # Base top-left to bottom-right quilt shading
                if x < 18 and y < 21:
                    col = blue[4]
                elif x < 31:
                    col = blue[3]
                else:
                    col = blue[2]
                # Quilted diamond/tuft stitching texture
                if (x + y) % 6 == 0 and 11 <= x <= 35:
                    col = blue[2] if col != blue[2] else blue[1]
                elif (x + y) % 6 == 1 and 11 <= x <= 33 and y <= 21:
                    col = blue[5] if x < 22 else blue[4]
                c.set_px(x, y, col)

    # 6. Plump cream pillow at base of the paddles (x=13..34, y=13..18)
    c.hline(15, 32, 13, cream[0])
    c.hline(14, 33, 18, cream[0])
    for x in (14, 33):
        c.set_px(x, 14, cream[0])
        c.set_px(x, 17, cream[0])
    for y in (15, 16):
        c.set_px(13, y, cream[0])
        c.set_px(34, y, cream[0])

    # Pillow plush interior shading
    c.hline(15, 27, 14, cream[6])
    c.hline(28, 32, 14, cream[5])
    c.hline(14, 24, 15, cream[6])
    c.hline(25, 31, 15, cream[5])
    c.hline(32, 33, 15, cream[4])
    c.hline(14, 21, 16, cream[5])
    c.hline(22, 30, 16, cream[4])
    c.hline(31, 33, 16, cream[3])
    c.hline(15, 22, 17, cream[3])
    c.hline(23, 31, 17, cream[2])
    c.set_px(32, 17, cream[1])
    # Subtle soft pillow crease accent
    c.set_px(16, 16, cream[4])
    c.set_px(31, 15, cream[3])

    # 7. Foreground Teak Footboard (3/4 top rail + recessed paneled front face + legs)
    # Footboard top rail (y=22..23, x=10..37)
    c.hline(10, 37, 22, cha[0])
    c.hline(10, 26, 23, cha[6])
    c.hline(27, 37, 23, cha[5])

    # Footboard front face (y=24..28, x=10..37)
    c.hline(10, 25, 24, cha[4])
    c.hline(26, 37, 24, cha[3])
    c.rect(10, 25, 37, 27, cha[4])
    # Three recessed carved teak panels on footboard front
    for px0, px1 in ((12, 18), (21, 26), (29, 35)):
        c.hline(px0, px1, 25, cha[2])
        c.vline(px0, 25, 27, cha[2])
        c.rect(px0 + 1, 26, px1, 27, cha[3])
        c.hline(px0 + 1, px1, 27, cha[5] if px0 < 25 else cha[4])
    c.hline(10, 37, 28, cha[2])
    c.hline(10, 37, 29, cha[0])

    # Footboard corner posts & legs (left x=6..9, right x=38..41, y=20..30)
    for px0, lit_bias in ((6, True), (38, False)):
        c.rect(px0, 21, px0 + 3, 30, cha[0])
        c.hline(px0 + 1, px0 + 2, 20, cha[0])
        # Post top cap (3/4 top face)
        c.set_px(px0 + 1, 21, cha[7] if lit_bias else cha[6])
        c.set_px(px0 + 2, 21, cha[6] if lit_bias else cha[5])
        c.set_px(px0 + 1, 22, cha[5] if lit_bias else cha[4])
        c.set_px(px0 + 2, 22, cha[4] if lit_bias else cha[3])
        # Front face of post & leg down to y=29, outline at y=30
        for py in range(23, 30):
            c.set_px(px0 + 1, py, cha[5] if lit_bias else cha[4])
            c.set_px(px0 + 2, py, cha[3] if lit_bias else cha[2])
        c.hline(px0, px0 + 3, 30, cha[0])

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-harbor-clam-steamer-cart (48x32)
# ---------------------------------------------------------------------------
def stamp_fan_shell(canvas, cx, cy, tilt=0):
    """Draw a 7x5 fan-shaped clam/scallop shell with radiating ridges."""
    cream = PALETTE["cream"]
    # Relative coordinates for a wider-top, narrow-hinge fan shell
    rows = [
        (-2, -2, 2),
        (-1, -3, 3),
        (0, -3, 3),
        (1, -2, 2),
        (2, -1, 1),
    ]
    pts = set()
    for dy, x0, x1 in rows:
        shift = 0
        if tilt < 0 and dy <= -1:
            shift = -1
        elif tilt > 0 and dy <= -1:
            shift = 1
        for dx in range(x0 + shift, x1 + shift + 1):
            pts.add((cx + dx, cy + dy))

    for x, y in pts:
        is_edge = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in pts:
                is_edge = True
                break
        dx = x - cx
        dy = y - cy
        if is_edge:
            # Darkest cream outline around shell perimeter, slightly softer on sunlit top scalloped edge
            if dy == -2 and dx <= 0:
                canvas.set_px(x, y, cream[1])
            else:
                canvas.set_px(x, y, cream[0])
        else:
            # Radiating fluted shell ribs
            if dx in (-2, 0, 2):
                canvas.set_px(x, y, cream[6] if (dx <= 0 and dy <= 0) else cream[5])
            else:
                canvas.set_px(x, y, cream[3] if dy <= 0 else cream[2])


def draw_tilted_copper_lid(canvas):
    orange = PALETTE["orange"]
    rad = math.radians(26.0)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = math.sin(rad), -math.cos(rad)
    rx0, ry0 = 25.2, 8.8

    w, h = canvas.w, canvas.h
    mask = [[False] * w for _ in range(h)]
    uv_map = {}

    for y in range(h):
        for x in range(w):
            dx = x - rx0
            dy = y - ry0
            u = dx * ux + dy * uy
            v = dx * vx + dy * vy

            inside = False
            # Rolled rim & concave lid underside
            if abs(u) <= 9.3 and -1.5 <= v <= 0.9:
                if v >= -0.4 or abs(u) <= 8.2:
                    inside = True
            # Domed copper top
            if abs(u) <= 9.0 and v > 0.5:
                dome_h = 5.6 * math.sqrt(max(0.0, 1.0 - (u / 9.0) ** 2))
                if v <= 0.7 + dome_h:
                    inside = True
            # Small top loop handle on dome peak
            if -2.2 <= u <= 2.2 and 5.6 <= v <= 7.7:
                inside = True

            if inside:
                mask[y][x] = True
                uv_map[(x, y)] = (u, v)

    mask = clean_spurs(mask, w, h)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            u, v = uv_map[(x, y)]
            # Small opening inside the lid handle loop
            if abs(u) <= 0.7 and 6.2 <= v <= 6.8:
                canvas.set_px(x, y, orange[0])
                continue
            if is_boundary(mask, x, y, w, h):
                canvas.set_px(x, y, orange[0])
                continue

            if v < -0.35:
                # Dark concave copper underside behind the shells
                canvas.set_px(x, y, orange[1])
            elif v <= 0.85:
                # Rolled lid lip catching top-left light
                if u < -2.0:
                    canvas.set_px(x, y, orange[5])
                elif u < 3.5:
                    canvas.set_px(x, y, orange[4])
                else:
                    canvas.set_px(x, y, orange[2])
            elif v > 5.8:
                # Lid handle highlight
                canvas.set_px(x, y, orange[5] if u <= 0 else orange[3])
            else:
                # Rounded copper dome shading (top-left light)
                if u < -2.2 and v > 2.2:
                    canvas.set_px(x, y, orange[5])
                elif u < 1.2:
                    canvas.set_px(x, y, orange[4])
                elif u < 4.5:
                    canvas.set_px(x, y, orange[3])
                elif u < 6.8:
                    canvas.set_px(x, y, orange[2])
                else:
                    canvas.set_px(x, y, orange[1])


def draw_solid_blue_wheel(canvas, cx, cy):
    blue = PALETTE["blue"]
    steel = PALETTE["steel"]
    rx, ry = 5.6, 6.1

    # 1. 3/4 tire slab depth shifted 1px right/down
    for y in range(int(cy - ry - 1), int(cy + ry + 3)):
        for x in range(int(cx - rx - 1), int(cx + rx + 3)):
            dx = (x - (cx + 0.9)) / rx
            dy = (y - (cy + 0.6)) / ry
            if dx * dx + dy * dy <= 1.0:
                canvas.set_px(x, y, blue[0])

    # 2. Front solid blue wheel disc
    w, h = canvas.w, canvas.h
    mask = [[False] * w for _ in range(h)]
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_boundary(mask, x, y, w, h):
                canvas.set_px(x, y, blue[0])
                continue

            dx = x - cx
            dy = y - cy
            dist = math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)

            # Outer beveled wooden wheel rim
            if dist >= 0.72:
                if dx + dy < -1.0:
                    canvas.set_px(x, y, blue[5])
                elif dx + dy < 2.2:
                    canvas.set_px(x, y, blue[4])
                else:
                    canvas.set_px(x, y, blue[1])
            else:
                # Flat solid planked blue disc interior
                if int(round(dy)) in (-2, 2):
                    # Subtle horizontal plank seam across solid wheel face
                    canvas.set_px(x, y, blue[2] if dx < 1 else blue[1])
                elif dx + dy * 0.7 < -0.5:
                    canvas.set_px(x, y, blue[4])
                elif dx + dy * 0.7 < 2.5:
                    canvas.set_px(x, y, blue[3])
                else:
                    canvas.set_px(x, y, blue[2])

    # 3. Raised central steel axle hubcap (3x3)
    hx, hy = int(round(cx)), int(round(cy))
    canvas.rect(hx - 1, hy - 1, hx + 1, hy + 1, steel[0])
    canvas.set_px(hx - 1, hy - 1, steel[6])
    canvas.set_px(hx, hy - 1, steel[5])
    canvas.set_px(hx - 1, hy, steel[4])
    canvas.set_px(hx, hy, steel[3])


def build_clam_steamer_cart():
    c = PixelCanvas(48, 32)
    orange = PALETTE["orange"]
    wood = PALETTE["wood"]
    pave = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under wheels & low steamer kettle
    c.hline(4, 13, 30, pave[0])
    c.hline(3, 14, 29, pave[1])
    c.hline(16, 31, 29, pave[0])
    c.hline(18, 29, 30, pave[1])
    c.hline(34, 43, 30, pave[0])
    c.hline(33, 44, 29, pave[1])

    # 2. Domed copper lid tilted back-right behind steamer opening
    draw_tilted_copper_lid(c)

    # 3. Wooden cart frame & side push-handles
    # Left push-handle (x=1..6, y=15..18)
    c.rect(1, 15, 6, 18, wood[0])
    c.hline(2, 5, 16, wood[6])
    c.hline(2, 5, 17, wood[4])
    # Right push-handle (x=41..46, y=15..18)
    c.rect(41, 15, 46, 18, wood[0])
    c.hline(42, 45, 16, wood[5])
    c.hline(42, 45, 17, wood[3])
    # Main horizontal axle & cradle beam spanning between wheels
    c.rect(6, 19, 41, 23, wood[0])
    c.hline(7, 40, 20, wood[5])
    c.hline(7, 40, 21, wood[3])
    c.hline(7, 40, 22, wood[2])

    # 4. Round copper steamer pot (centered at x=13..34, sitting between the wheels)
    cx, top_cy, bot_cy = 23.5, 14.0, 24.2
    rx, top_ry, bot_ry = 10.5, 4.0, 3.8

    # Cylindrical copper body (front face + curved bottom)
    for x in range(13, 35):
        nx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(top_cy - top_ry * arc))
        y_front_rim = int(round(top_cy + top_ry * arc))
        y_bot = int(round(bot_cy + bot_ry * arc))

        for y in range(y_top, y_bot + 1):
            if x in (13, 34) or y == y_top or y == y_bot:
                c.set_px(x, y, orange[0])
            elif y < y_front_rim:
                # Inside open steamer pot before shells are placed
                c.set_px(x, y, orange[0] if y > y_top + 1 else orange[1])
            else:
                # Vertical cylindrical metallic copper shading
                if x in (14, 15):
                    col = orange[2]
                elif x == 16:
                    col = orange[4]
                elif x in (17, 18):
                    col = orange[5]
                elif x == 19:
                    col = orange[4]
                elif x <= 24:
                    col = orange[3]
                elif x <= 29:
                    col = orange[2]
                else:
                    col = orange[1]

                # Curved riveted copper belly band 4px below front rim
                band_y = y_front_rim + 4
                if y == band_y:
                    col = orange[0] if x in (14, 33) else (orange[5] if x < 23 else orange[3])
                    if x in (16, 20, 24, 28, 31):
                        col = orange[5] if x <= 24 else orange[4]
                elif y == band_y + 1:
                    col = orange[1] if x > 24 else orange[2]

                c.set_px(x, y, col)

    # Small recessed copper steamer firebox vent on lower center front
    c.rect(21, 24, 26, 26, orange[0])
    c.hline(22, 25, 25, orange[2])
    c.set_px(22, 25, orange[4])

    # 5. Heap of cream fan-shaped shells mounded inside steamer opening
    shell_positions = [
        (18, 11, -1),
        (28, 11, 1),
        (23, 10, 0),
        (17, 14, -1),
        (29, 14, 1),
        (21, 14, 0),
        (25, 14, 0),
    ]
    for sx, sy, stilt in shell_positions:
        stamp_fan_shell(c, sx, sy, stilt)

    # Redraw front-most rolled copper rim lip occluding the bottom of the clam heap
    for x in range(13, 35):
        nx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_rim = int(round(top_cy + top_ry * arc))
        if x in (13, 34):
            c.set_px(x, y_rim, orange[0])
        else:
            c.set_px(x, y_rim - 1, orange[0])
            if x < 21:
                rim_col = orange[5]
            elif x < 28:
                rim_col = orange[4]
            else:
                rim_col = orange[2]
            c.set_px(x, y_rim, rim_col)
            c.set_px(x, y_rim + 1, orange[1] if x > 26 else orange[2])

    # 6. Two solid blue cartwheels flanking the copper steamer
    draw_solid_blue_wheel(c, 7.5, 22.8)
    draw_solid_blue_wheel(c, 39.5, 22.8)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-harbor-lobster-claw-statue (32x32)
# ---------------------------------------------------------------------------
def build_lobster_claw_statue():
    c = PixelCanvas(32, 32)
    teal = PALETTE["teal"]
    conc = PALETTE["concrete"]
    pave = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under plinth
    c.hline(3, 28, 30, pave[0])
    c.set_px(2, 29, pave[1])
    c.set_px(2, 30, pave[1])
    c.set_px(29, 29, pave[1])
    c.set_px(29, 30, pave[1])

    # 2. Low rectangular plinth (x=3..28, y=18..29) with pale beveled front
    # Plinth outer silhouette outline
    c.hline(4, 27, 18, conc[0])
    c.hline(3, 28, 29, conc[0])
    c.vline(3, 19, 28, conc[0])
    c.vline(28, 19, 28, conc[0])

    # Plinth 3/4 top plane (y=19..22, x=4..27)
    c.rect(4, 19, 27, 22, conc[4])
    c.rect(4, 19, 10, 22, conc[5])
    c.hline(4, 19, 22, conc[5])
    # Cast shadow on plinth top to the right/under statue
    c.rect(20, 20, 26, 22, conc[2])
    c.hline(10, 25, 22, conc[3])

    # Plinth front face (y=23..28, x=4..27) with prominent pale beveled front
    c.hline(4, 23, 23, conc[6])
    c.hline(24, 27, 23, conc[5])
    c.vline(4, 24, 28, conc[4])
    c.vline(27, 24, 28, conc[2])

    # Pale beveled front tablet (x=5..26, y=24..28)
    c.hline(5, 25, 24, conc[6])          # Bright top bevel
    c.vline(5, 24, 27, conc[6])          # Bright left bevel
    c.rect(6, 25, 25, 27, conc[5])       # Pale front panel body
    c.hline(6, 17, 25, conc[6])          # Extra pale top-left sheen
    c.vline(6, 25, 26, conc[6])
    c.hline(10, 21, 26, conc[4])         # Subtle carved inscription groove
    c.vline(26, 24, 28, conc[3])         # Right shaded bevel
    c.hline(5, 17, 28, conc[3])          # Bottom shaded bevel (left)
    c.hline(18, 26, 28, conc[2])         # Bottom shaded bevel (right)

    # 3. Verdigris bronze lobster statue
    # Sculpted side walking legs gripping plinth top
    for lx, ly in ((7, 17), (8, 16), (6, 18), (7, 19), (8, 19)):
        c.set_px(lx, ly, teal[0])
    c.set_px(8, 17, teal[4])
    c.set_px(7, 18, teal[3])
    c.set_px(9, 16, teal[3])
    c.set_px(9, 17, teal[2])

    for rx_p, ry_p in ((24, 17), (23, 16), (25, 18), (24, 19), (23, 19)):
        c.set_px(rx_p, ry_p, teal[0])
    c.set_px(23, 17, teal[3])
    c.set_px(24, 18, teal[2])
    c.set_px(22, 16, teal[2])
    c.set_px(22, 17, teal[1])

    # Folded segmented tail & spread 5-lobed tail fan on plinth top (y=15..22, x=8..23)
    # Spread tail fan lobes at y=20..22
    c.hline(9, 22, 22, teal[0])
    c.set_px(8, 21, teal[0])
    c.set_px(23, 21, teal[0])
    c.set_px(8, 20, teal[0])
    c.set_px(23, 20, teal[0])
    for x in range(9, 23):
        if x in (11, 14, 17, 20):
            # Scalloped fan lobe dividers
            c.set_px(x, 21, teal[1])
            c.set_px(x, 20, teal[2])
        elif x < 14:
            c.set_px(x, 21, teal[4])
            c.set_px(x, 20, teal[5] if x in (9, 12) else teal[4])
        elif x < 18:
            c.set_px(x, 21, teal[3])
            c.set_px(x, 20, teal[4])
        else:
            c.set_px(x, 21, teal[2])
            c.set_px(x, 20, teal[3] if x == 18 else teal[2])

    # Three folded abdominal tail rings above the tail fan (y=15..19)
    tail_rings = [
        (19, 9, 22, True),
        (18, 9, 22, False),
        (17, 10, 21, True),
        (16, 10, 21, False),
        (15, 11, 20, True),
    ]
    for y, x0, x1, is_crease in tail_rings:
        c.set_px(x0, y, teal[0])
        c.set_px(x1, y, teal[0])
        for x in range(x0 + 1, x1):
            if is_crease:
                c.set_px(x, y, teal[1] if x > 14 else teal[2])
            else:
                if x <= 13:
                    c.set_px(x, y, teal[5])
                elif x <= 16:
                    c.set_px(x, y, teal[4])
                elif x <= 18:
                    c.set_px(x, y, teal[3])
                else:
                    c.set_px(x, y, teal[2])

    # Sculpted carapace & pointed rostrum head (x=10..21, y=7..14)
    carapace_rows = {
        14: (10, 21),
        13: (10, 21),
        12: (10, 21),
        11: (11, 20),
        10: (11, 20),
        9: (12, 19),
        8: (14, 17),
        7: (15, 16),
    }
    for y, (x0, x1) in carapace_rows.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 7:
                c.set_px(x, y, teal[0])
            elif y == 8:
                c.set_px(x, y, teal[5] if x == 15 else teal[3])
            elif y == 13 and 12 <= x <= 19:
                # Cervical carapace groove
                c.set_px(x, y, teal[1] if x >= 16 else teal[2])
            else:
                if x <= 13:
                    c.set_px(x, y, teal[5] if y <= 12 else teal[4])
                elif x <= 16:
                    c.set_px(x, y, teal[4] if y <= 11 else teal[3])
                elif x <= 18:
                    c.set_px(x, y, teal[3] if y <= 10 else teal[2])
                else:
                    c.set_px(x, y, teal[1])

    # Beaded bronze eye stalks at head sides
    c.set_px(12, 9, teal[0])
    c.set_px(13, 9, teal[5])
    c.set_px(19, 9, teal[0])
    c.set_px(18, 9, teal[3])

    # Shoulder/wrist joints linking carapace to raised claws (y=11..13)
    c.rect(6, 11, 10, 13, teal[0])
    c.hline(7, 10, 12, teal[3])
    c.set_px(7, 11, teal[4])
    c.set_px(8, 11, teal[3])
    c.set_px(9, 11, teal[2])

    c.rect(21, 11, 25, 13, teal[0])
    c.hline(21, 24, 12, teal[2])
    c.set_px(22, 11, teal[3])
    c.set_px(23, 11, teal[2])
    c.set_px(24, 11, teal[1])

    # Left Broad Raised Claw (x=2..12, y=1..11) with open pincer cleft
    left_claw = {
        1: "   ###     ",
        2: "  #55#  ## ",
        3: " #554#  #4#",
        4: "#5544# #43#",
        5: "#54433##42#",
        6: "#544431332#",
        7: "#444333221#",
        8: "#44333221# ",
        9: " #4333221# ",
        10: "  #32211#  ",
    }
    for y, pattern in left_claw.items():
        for idx, ch in enumerate(pattern):
            if ch == " ":
                continue
            x = 2 + idx
            if ch == "#":
                c.set_px(x, y, teal[0])
            else:
                c.set_px(x, y, teal[int(ch)])

    # Right Broad Raised Claw (x=19..29, y=1..11) lit from top-left
    right_claw = {
        1: "     ###   ",
        2: " ##  #53#  ",
        3: "#5#  #432# ",
        4: "#53# #4332#",
        5: "#43##44331#",
        6: "#442144331#",
        7: "#444333221#",
        8: " #44333221#",
        9: " #3332221# ",
        10: "  #33221#  ",
    }
    for y, pattern in right_claw.items():
        for idx, ch in enumerate(pattern):
            if ch == " ":
                continue
            x = 19 + idx
            if ch == "#":
                c.set_px(x, y, teal[0])
            else:
                c.set_px(x, y, teal[int(ch)])

    return c.img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-paddle-fan-headboard", 48, 32, build_paddle_fan_headboard()),
        ("fa-harbor-clam-steamer-cart", 48, 32, build_clam_steamer_cart()),
        ("fa-harbor-lobster-claw-statue", 32, 32, build_lobster_claw_statue()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()