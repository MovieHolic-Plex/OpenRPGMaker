import math
import os
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw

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


def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def dist_to_seg(px: float, py: float, x0: float, y0: float, x1: float, y1: float) -> float:
    dx = x1 - x0
    dy = y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return math.hypot(px - x0, py - y0)
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    return math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))


class Layer:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.px = {}

    def set(self, x: int, y: int, hex_col: str):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[(x, y)] = hex_to_rgb(hex_col)

    def erase(self, x: int, y: int):
        self.px.pop((x, y), None)

    def has(self, x: int, y: int) -> bool:
        return (x, y) in self.px

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, hex_col: str):
        rgb = hex_to_rgb(hex_col)
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[(x, y)] = rgb

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, hex_col: str):
        rgb = hex_to_rgb(hex_col)
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[(x, y)] = rgb

    def fill_capsule(self, x0: float, y0: float, x1: float, y1: float, r: float, hex_col: str):
        rgb = hex_to_rgb(hex_col)
        x_min = max(0, int(math.floor(min(x0, x1) - r - 1)))
        x_max = min(self.w - 1, int(math.ceil(max(x0, x1) + r + 1)))
        y_min = max(0, int(math.floor(min(y0, y1) - r - 1)))
        y_max = min(self.h - 1, int(math.ceil(max(y0, y1) + r + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if dist_to_seg(x, y, x0, y0, x1, y1) <= r:
                    self.px[(x, y)] = rgb

    def fill_poly(self, pts, hex_col: str):
        mask = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        rgb = hex_to_rgb(hex_col)
        for y in range(self.h):
            for x in range(self.w):
                if mask.getpixel((x, y)) > 0:
                    self.px[(x, y)] = rgb

    def outline_4(self, hex_col: str):
        rgb = hex_to_rgb(hex_col)
        add = []
        for (x, y) in list(self.px.keys()):
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in self.px:
                    add.append((nx, ny))
        for pos in add:
            self.px[pos] = rgb

    def composite_onto(self, dst: "Layer"):
        for pos, rgb in self.px.items():
            dst.px[pos] = rgb

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        for (x, y), (r, g, b) in self.px.items():
            img.putpixel((x, y), (r, g, b, 255))
        return img


def build_extruded_brass_key(w: int, h: int, top_mask: set, collar_pts: set) -> Layer:
    Y = PALETTE["yellow"]
    layer = Layer(w, h)

    # Extrude top plane straight down by +2 px to create 3/4 vertical front face
    front_1 = {(x, y + 1) for (x, y) in top_mask if (x, y + 1) not in top_mask}
    front_2 = {(x, y + 2) for (x, y) in top_mask if (x, y + 2) not in top_mask and (x, y + 2) not in front_1}

    for (x, y) in front_2:
        layer.set(x, y, Y[1])
    for (x, y) in front_1:
        # Leftward front facets catch slightly warmer mid-dark brass
        if (x - 1, y) not in front_1 and (x - 1, y) not in top_mask:
            layer.set(x, y, Y[3])
        else:
            layer.set(x, y, Y[2])

    for (x, y) in top_mask:
        top_edge = (x, y - 1) not in top_mask
        left_edge = (x - 1, y) not in top_mask
        bottom_edge = (x, y + 1) not in top_mask
        right_edge = (x + 1, y) not in top_mask

        if (x, y) in collar_pts:
            col = Y[5] if (top_edge or left_edge) else Y[4]
        elif top_edge and left_edge:
            col = Y[5]
        elif top_edge or left_edge:
            col = Y[4]
        elif bottom_edge or right_edge:
            col = Y[3]
        else:
            col = Y[4]
        layer.set(x, y, col)

    layer.outline_4(Y[0])
    return layer


def draw_fan_of_keys() -> Image.Image:
    w, h = 48, 32
    canvas = Layer(w, h)
    S = PALETTE["steel"]
    Y = PALETTE["yellow"]
    SH0 = PALETTE["asphalt"][0]
    SH1 = PALETTE["pavement"][0]

    # --- 1. Thick Iron Ring (upper-left, 3/4 flat torus) ---
    ring_top = set()
    cx, cy = 9.5, 8.0
    for y in range(h):
        for x in range(w):
            d_out = ((x - cx) / 6.2) ** 2 + ((y - cy) / 3.8) ** 2
            d_in = ((x - cx) / 3.4) ** 2 + ((y - cy) / 2.0) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                ring_top.add((x, y))

    ring_layer = Layer(w, h)
    r_f1 = {(x, y + 1) for (x, y) in ring_top if (x, y + 1) not in ring_top}
    r_f2 = {(x, y + 2) for (x, y) in ring_top if (x, y + 2) not in ring_top and (x, y + 2) not in r_f1}

    for (x, y) in r_f2:
        ring_layer.set(x, y, S[1])
    for (x, y) in r_f1:
        ring_layer.set(x, y, S[2])
    for (x, y) in ring_top:
        if x + y <= 14:
            ring_layer.set(x, y, S[5])
        elif x + y <= 17:
            ring_layer.set(x, y, S[4])
        else:
            ring_layer.set(x, y, S[3])
    # Bright specular glint on top-left arc of iron ring
    for gx, gy in ((6, 5), (7, 5), (8, 5), (5, 6)):
        if (gx, gy) in ring_top:
            ring_layer.set(gx, gy, S[6])
    ring_layer.outline_4(S[0])

    # --- 2. Key 1: Upper-Right Giant Brass Key ---
    k1_top = set()
    k1_collar = set()
    # Ornate bow
    for y in range(3, 8):
        for x in range(15, 22):
            if (x in (15, 21) and y in (3, 7)):
                continue
            if x in (17, 18) and y in (5, 6):
                continue
            k1_top.add((x, y))
    # Collar
    for y in range(3, 8):
        for x in range(22, 24):
            k1_top.add((x, y))
            k1_collar.add((x, y))
    # Shaft
    for y in range(4, 6):
        for x in range(24, 45):
            k1_top.add((x, y))
    # Three widely spaced square teeth pointing down toward viewer
    for tx in (31, 37, 43):
        for dx in (0, 1):
            for y in range(6, 10):
                k1_top.add((tx + dx, y))
    key1_layer = build_extruded_brass_key(w, h, k1_top, k1_collar)
    key1_layer.set(22, 4, Y[5])
    key1_layer.set(31, 6, Y[5])
    key1_layer.set(37, 6, Y[5])

    # --- 3. Key 2: Middle Diagonal Giant Brass Key ---
    k2_top = set()
    k2_collar = set()
    # Bow
    for y in range(9, 14):
        for x in range(14, 20):
            if (x in (14, 19) and y in (9, 13)):
                continue
            if x in (16, 17) and y == 11:
                continue
            k2_top.add((x, y))
    # Collar
    for y in range(11, 15):
        for x in range(20, 22):
            k2_top.add((x, y))
            k2_collar.add((x, y))
    # Diagonal shaft from (21, 12.5) to (40, 18.5)
    for x in range(21, 41):
        yc = 12.3 + (x - 21) * (6.2 / 19.0)
        y0 = int(round(yc))
        k2_top.add((x, y0))
        k2_top.add((x, y0 + 1))
    # Three widely spaced square teeth pointing down toward viewer
    for tx, ty0 in ((27, 15), (33, 17), (39, 19)):
        for dx in (0, 1):
            for y in range(ty0, ty0 + 4):
                k2_top.add((tx + dx, y))
    key2_layer = build_extruded_brass_key(w, h, k2_top, k2_collar)

    # --- 4. Key 3: Lower-Front Fanned Giant Brass Key ---
    k3_top = set()
    k3_collar = set()
    # Bow
    for y in range(13, 18):
        for x in range(5, 11):
            if (x in (5, 10) and y in (13, 17)):
                continue
            if x in (7, 8) and y == 15:
                continue
            k3_top.add((x, y))
    # Collar
    for y in range(16, 20):
        for x in range(10, 12):
            k3_top.add((x, y))
            k3_collar.add((x, y))
    # Steeper diagonal shaft from (11, 17.5) to (22, 23.0)
    for x in range(11, 23):
        yc = 17.3 + (x - 11) * (5.5 / 11.0)
        y0 = int(round(yc))
        k3_top.add((x, y0))
        k3_top.add((x, y0 + 1))
    # Three widely spaced square teeth pointing down toward viewer
    for tx, ty0 in ((11, 19), (16, 21), (21, 23)):
        for dx in (0, 1):
            for y in range(ty0, ty0 + 4):
                k3_top.add((tx + dx, y))
    key3_layer = build_extruded_brass_key(w, h, k3_top, k3_collar)

    # Assemble objects onto temporary layer to generate crisp floor contact shadow
    objs = Layer(w, h)
    ring_layer.composite_onto(objs)
    key1_layer.composite_onto(objs)
    key2_layer.composite_onto(objs)
    key3_layer.composite_onto(objs)

    # Interlock the iron ring visibly OVER the inner bars of the three key bows
    for ix, iy, col in (
        (15, 6, S[4]), (16, 6, S[3]), (15, 7, S[2]), (16, 7, S[0]),
        (14, 10, S[3]), (15, 10, S[3]), (14, 11, S[2]), (15, 11, S[0]),
        (7, 13, S[3]), (8, 13, S[3]), (7, 14, S[1]), (8, 14, S[0]),
    ):
        objs.set(ix, iy, col)

    # Ground contact shadow underneath ring and keys
    shadow = Layer(w, h)
    for (x, y) in objs.px:
        if y + 1 < h and (x, y + 1) not in objs.px:
            shadow.set(x, y + 1, SH0)
        if x + 1 < w and y + 1 < h and (x + 1, y + 1) not in objs.px and (x + 1, y + 1) not in shadow.px:
            shadow.set(x + 1, y + 1, SH1)

    shadow.composite_onto(canvas)
    objs.composite_onto(canvas)
    return canvas.to_image()


def draw_gold_flange(w: int, h: int, cx: float, cy: float, rx: float, ry: float, rim_h: int, with_hole: bool) -> Layer:
    Y = PALETTE["yellow"]
    layer = Layer(w, h)
    top_pts = set()
    for y in range(h):
        for x in range(w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                top_pts.add((x, y))

    # Front vertical flange thickness
    for dy in range(rim_h, 0, -1):
        for (x, y) in top_pts:
            ny = y + dy
            if (x, ny) not in top_pts:
                if dy == rim_h:
                    col = Y[1] if x >= cx - 1 else Y[2]
                else:
                    if x < cx - 3:
                        col = Y[3]
                    elif x <= cx + 2:
                        col = Y[4] if x < cx else Y[2]
                    else:
                        col = Y[1]
                layer.set(x, ny, col)

    # Top elliptical plane shading (top-left light)
    for (x, y) in top_pts:
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        r2 = nx * nx + ny * ny
        top_edge = (x, y - 1) not in top_pts
        left_edge = (x - 1, y) not in top_pts

        if (top_edge or left_edge) and (nx + ny < 0.2):
            col = Y[5]
        elif 0.32 <= r2 <= 0.52:
            # Subtle lathe-turned decorative groove on broad flange face
            col = Y[2] if (nx + ny > 0) else Y[3]
        elif nx + ny < -0.35:
            col = Y[5]
        elif nx + ny < 0.25:
            col = Y[4]
        else:
            col = Y[3]
        layer.set(x, y, col)

    if with_hole:
        # Central axial spindle bore hole on top plane
        ix = int(round(cx))
        iy = int(round(cy))
        for hx in range(ix - 1, ix + 2):
            layer.set(hx, iy, Y[0])
            layer.set(hx, iy - 1, Y[1])
        layer.set(ix, iy + 1, Y[5])
        layer.set(ix + 1, iy + 1, Y[4])

    layer.outline_4(Y[0])
    return layer


def draw_ribbon_spool() -> Image.Image:
    w, h = 32, 32
    canvas = Layer(w, h)
    Y = PALETTE["yellow"]
    SH0 = PALETTE["asphalt"][0]
    SH1 = PALETTE["pavement"][0]

    # Violet silk palette shades (all exact colors from PALETTE, outlined in ink[0])
    V0 = PALETTE["ink"][0]       # #1a1226 outline
    V1 = PALETTE["ink"][1]       # #2b203f deep violet shadow
    V2 = PALETTE["rooftile"][1]  # #562945 rich plum-violet crease
    V3 = PALETTE["ink"][2]       # #3d2f52 mid-dark royal violet
    V4 = PALETTE["navy"][4]      # #5a68a8 vibrant periwinkle-violet
    V5 = PALETTE["navy"][5]      # #8690c4 bright lavender-violet
    V6 = PALETTE["white"][3]     # #d0ccd4 pale lilac silk sheen

    cx = 11.0

    # --- 1. Ground contact shadow under standing flange and floor ribbon ---
    shadow = Layer(w, h)
    shadow.fill_ellipse(cx + 0.5, 25.0, 8.8, 3.8, SH1)
    shadow.fill_ellipse(cx, 24.8, 8.2, 3.4, SH0)

    # --- 2. Broad Bottom Gold Flange (standing flat on floor) ---
    bot_flange = draw_gold_flange(w, h, cx=cx, cy=22.0, rx=7.8, ry=3.2, rim_h=2, with_hole=False)
    # Cast shadow on upper face of bottom flange right around the spool core
    for y in range(19, 24):
        for x in range(6, 17):
            if bot_flange.has(x, y) and bot_flange.px[(x, y)] != hex_to_rgb(Y[0]):
                if ((x - cx) / 6.0) ** 2 + ((y - 21.5) / 2.4) ** 2 <= 1.0:
                    bot_flange.set(x, y, Y[2] if x < cx else Y[1])

    # --- 3. Wound Violet Silk Middle Core ---
    core = Layer(w, h)
    for y in range(10, 23):
        for x in range(7, 16):
            if y >= 20:
                if ((x - cx) / 4.6) ** 2 + ((y - 20.5) / 2.0) ** 2 > 1.0:
                    continue
            # Cylindrical silk shading + horizontal wound ribbon ridges
            curve_y = y - (1 if 9 <= x <= 13 else 0)
            is_groove = (curve_y % 3 == 0)
            if x == 7:
                col = V3 if is_groove else V4
            elif x in (8, 9):
                col = V4 if is_groove else (V6 if (x == 8 and curve_y % 3 == 1) else V5)
            elif x in (10, 11):
                col = V3 if is_groove else V4
            elif x in (12, 13):
                col = V2 if is_groove else V3
            else:
                col = V1 if is_groove else V2
            # Drop shadow directly under overhanging top gold flange
            if y <= 13:
                col = V1 if x >= 11 else V2
            core.set(x, y, col)
    core.outline_4(V0)

    # --- 4. Unwinding Violet Silk Ribbon into Forked Swallowtail on Floor ---
    ribbon = Layer(w, h)
    # Draping ribbon body from right side of core down onto floor
    ribbon_pts = set()
    for t_step in range(45):
        t = t_step / 44.0
        # Quadratic Bezier from (14.5, 17.0) -> (18.5, 22.8) -> (23.8, 24.5)
        bx = (1 - t) ** 2 * 14.5 + 2 * (1 - t) * t * 18.5 + t ** 2 * 23.8
        by = (1 - t) ** 2 * 17.0 + 2 * (1 - t) * t * 22.8 + t ** 2 * 24.5
        rad = 2.2 + 0.3 * math.sin(t * math.pi)
        for y in range(int(by - 4), int(by + 5)):
            for x in range(int(bx - 4), int(bx + 5)):
                if math.hypot(x - bx, y - by) <= rad:
                    ribbon_pts.add((x, y))

    # Upper-right prong of forked tail on floor: tapers cleanly to (29, 21)
    upper_prong = [(23, 22), (29, 21), (29, 22), (24, 24)]
    # Lower-front prong of forked tail on floor: tapers cleanly to (28, 28)
    lower_prong = [(22, 25), (24, 25), (28, 28), (27, 28), (22, 27)]

    tmp_p = Layer(w, h)
    tmp_p.fill_poly(upper_prong, V4)
    tmp_p.fill_poly(lower_prong, V4)
    for pos in tmp_p.px:
        ribbon_pts.add(pos)

    # Carve sharp V-notch swallowtail cutout so the fork reads crisp at 1x
    for vx, vy in (
        (25, 25), (26, 24), (26, 25), (27, 23), (27, 24), (27, 25), (27, 26),
        (28, 23), (28, 24), (28, 25), (28, 26), (29, 23), (29, 24), (29, 25), (29, 26), (29, 27),
    ):
        ribbon_pts.discard((vx, vy))

    # Shade silk waves across draping curve and forked floor tail
    for (x, y) in ribbon_pts:
        wave = (x - 15) * 0.7 - (y - 17) * 0.35
        bottom_edge = (x, y + 1) not in ribbon_pts
        top_edge = (x, y - 1) not in ribbon_pts

        if bottom_edge and y >= 21:
            col = V1
        elif 15 <= x <= 17 and 15 <= y <= 18:
            col = V6 if top_edge else V5
        elif 18 <= x <= 20 and 19 <= y <= 23:
            col = V2 if bottom_edge else V3
        elif 21 <= x <= 24 and 21 <= y <= 25:
            col = V6 if (x == 22 and y == 23) else V5
        elif x >= 25:
            col = V5 if top_edge else (V4 if wave > 2.0 else V3)
        else:
            col = V4
        ribbon.set(x, y, col)

    ribbon.outline_4(V0)

    # Floor contact shadow under ribbon tail
    for (x, y) in ribbon.px:
        if x >= 18 and y >= 22 and y + 1 < h and (x, y + 1) not in ribbon.px:
            shadow.set(x, y + 1, SH0)

    # --- 5. Broad Top Gold Flange (clearly visible 3/4 top plane) ---
    top_flange = draw_gold_flange(w, h, cx=cx, cy=6.5, rx=8.0, ry=3.5, rim_h=2, with_hole=True)

    # Composite in back-to-front 3/4 painter's order
    shadow.composite_onto(canvas)
    bot_flange.composite_onto(canvas)
    core.composite_onto(canvas)
    ribbon.composite_onto(canvas)
    # Seamless tangent blend where ribbon peels off the wound core
    for sy, scol in ((16, V5), (17, V5), (18, V4), (19, V3)):
        canvas.set(15, sy, scol)
    top_flange.composite_onto(canvas)

    return canvas.to_image()


def build_leaf_tuft(w: int, h: int, puffs, droop_tips, cx_ref: float, cy_ref: float) -> Layer:
    B = PALETTE["blue"]
    layer = Layer(w, h)
    pts = set()

    for px, py, prx, pry in puffs:
        for y in range(h):
            for x in range(w):
                if ((x - px) / prx) ** 2 + ((y - py) / pry) ** 2 <= 1.0:
                    pts.add((x, y))

    for tx, ty in droop_tips:
        pts.add((tx, ty))
        pts.add((tx, ty - 1))

    # Shade tuft as compact 3/4 foliage crown with individual leaf-clump highlights
    for (x, y) in pts:
        rel_x = x - cx_ref
        rel_y = y - cy_ref
        top_edge = (x, y - 1) not in pts
        left_edge = (x - 1, y) not in pts
        bottom_edge = (x, y + 1) not in pts
        right_edge = (x + 1, y) not in pts

        # Leaf cluster texture bumps
        clump = ((x * 3 + y * 5) % 4 == 0)
        if bottom_edge or rel_y >= 4.2:
            col = B[1]
        elif right_edge and rel_y >= 1.0:
            col = B[1]
        elif rel_y <= -1.8 and rel_x <= 1.5:
            col = B[5] if (top_edge or left_edge or not clump) else B[4]
        elif rel_y <= 0.8 and rel_x <= 2.5:
            col = B[5] if (rel_x <= -2.0 and rel_y <= -0.5 and not clump) else B[4]
        elif rel_y <= 2.2:
            col = B[4] if (rel_x <= -1.5 and not clump) else B[3]
        else:
            col = B[2] if not clump else B[1]
        layer.set(x, y, col)

    # Crisp internal leaf-cluster scallops so canopy reads leafy rather than smooth plastic
    for px, py, prx, _ in puffs[:3]:
        sx = int(round(px + prx * 0.4))
        sy = int(round(py + 1.2))
        if (sx, sy) in pts and (sx, sy + 1) in pts:
            layer.set(sx, sy, B[2])
        hx = int(round(px - prx * 0.35))
        hy = int(round(py - 0.8))
        if (hx, hy) in pts:
            layer.set(hx, hy, B[5])

    layer.outline_4(B[0])
    return layer


def draw_wishbone_tree() -> Image.Image:
    w, h = 32, 48
    canvas = Layer(w, h)
    S = PALETTE["steel"]
    SH0 = PALETTE["asphalt"][0]
    SH1 = PALETTE["pavement"][0]

    # --- 1. Ground contact shadows & hollow pockets under exposed arched roots ---
    shadow = Layer(w, h)
    shadow.fill_ellipse(15.5, 42.5, 11.5, 3.2, SH1)
    shadow.fill_ellipse(15.5, 42.2, 9.0, 2.4, SH0)

    # --- 2. Silver Willow Trunk: Exposed Roots -> Wishbone Loop -> Closed Knot ---
    trunk_mask = Layer(w, h)

    # 5 distinct exposed roots gripping ground
    roots = [
        # Far-left root
        ((12.5, 36.5), (7.5, 38.5), 1.7, (7.5, 38.5), (3.0, 41.5), 1.1),
        # Front-left root
        ((13.5, 37.5), (10.5, 41.5), 1.7, (10.5, 41.5), (8.0, 44.5), 1.1),
        # Center-front root
        ((15.5, 38.0), (15.5, 41.5), 1.7, (15.5, 41.5), (16.0, 44.8), 1.1),
        # Front-right root
        ((17.5, 37.5), (20.5, 41.5), 1.7, (20.5, 41.5), (23.0, 44.5), 1.1),
        # Far-right root
        ((18.5, 36.5), (23.5, 38.5), 1.7, (23.5, 38.5), (28.0, 41.5), 1.1),
    ]
    for p0, p1, r1, p2, p3, r2 in roots:
        trunk_mask.fill_capsule(p0[0], p0[1], p1[0], p1[1], r1, S[4])
        trunk_mask.fill_capsule(p2[0], p2[1], p3[0], p3[1], r2, S[4])

    # Trunk base above roots (where wishbone splits)
    trunk_mask.fill_ellipse(15.5, 35.5, 4.2, 2.8, S[4])

    # Left bowed wishbone limb
    left_segs = [
        ((13.2, 34.5), (8.2, 29.5), 2.1),
        ((8.2, 29.5), (6.8, 24.5), 2.1),
        ((6.8, 24.5), (10.5, 19.5), 2.0),
    ]
    # Right bowed wishbone limb
    right_segs = [
        ((17.8, 34.5), (22.8, 29.5), 2.1),
        ((22.8, 29.5), (24.2, 24.5), 2.1),
        ((24.2, 24.5), (20.5, 19.5), 2.0),
    ]
    for p0, p1, r in left_segs + right_segs:
        trunk_mask.fill_capsule(p0[0], p0[1], p1[0], p1[1], r, S[4])

    # Closed Knot at top of wishbone loop (y = 13..20) + two short crown stems
    # Under-strand (right limb crossing up-left into left tuft)
    trunk_mask.fill_capsule(20.5, 19.5, 15.5, 16.8, 2.1, S[4])
    trunk_mask.fill_capsule(15.5, 16.8, 10.5, 12.5, 1.8, S[4])
    # Over-strand (left limb crossing up-right over the knot into right tuft)
    trunk_mask.fill_capsule(10.5, 19.5, 15.5, 16.8, 2.1, S[4])
    trunk_mask.fill_capsule(15.5, 16.8, 20.5, 12.5, 1.8, S[4])
    # Swollen braided knot wrap in center
    trunk_mask.fill_ellipse(15.5, 17.0, 3.8, 2.6, S[4])

    # Enforce clean open window inside the wishbone loop and open gaps between roots
    for y in range(21, 32):
        for x in range(11, 21):
            if ((x - 15.5) / 5.2) ** 2 + ((y - 26.2) / 5.5) ** 2 <= 1.0:
                trunk_mask.erase(x, y)

    # Carve distinct gaps between the 5 exposed arched roots near ground
    for gx, gy in (
        (6, 42), (7, 42), (7, 43), (6, 43),
        (12, 42), (12, 43), (12, 44), (13, 43), (13, 44),
        (18, 43), (18, 44), (19, 42), (19, 43), (19, 44),
        (24, 42), (25, 42), (24, 43), (25, 43),
    ):
        trunk_mask.erase(gx, gy)

    # Shade silver willow bark across the trunk, loop, knot, and exposed roots
    trunk = Layer(w, h)
    t_pts = set(trunk_mask.px.keys())
    for (x, y) in t_pts:
        left_open = (x - 1, y) not in t_pts
        right_open = (x + 1, y) not in t_pts
        top_open = (x, y - 1) not in t_pts
        bot_open = (x, y + 1) not in t_pts

        # Flowing vertical/curved bark grain
        grain = ((x + y // 2) % 3 == 0)

        if bot_open and y >= 34:
            col = S[2]
        elif right_open:
            col = S[2] if y < 38 else S[1]
        elif (top_open and left_open) or (left_open and y <= 34):
            col = S[6]
        elif top_open:
            col = S[6] if x <= 16 else S[5]
        elif left_open:
            col = S[5]
        else:
            # Cylindrical shading across each limb
            if x <= 11:
                col = S[5] if x <= 7 else (S[3] if grain else S[4])
            elif x >= 20:
                col = S[5] if x <= 22 else (S[2] if x >= 24 else (S[3] if grain else S[4]))
            else:
                col = S[5] if (x <= 15 and not grain) else (S[3] if grain else S[4])
        trunk.set(x, y, col)

    # Hand-sculpt the over-under Closed Knot twist details at (12..19, 15..20)
    # Dark crease where right strand tucks UNDER the front crossing left strand
    for kx, ky, kcol in (
        (17, 19, S[1]), (18, 18, S[1]), (17, 18, S[2]),
        (13, 16, S[1]), (14, 15, S[1]), (13, 15, S[2]),
        (15, 19, S[2]), (16, 19, S[1]),
        # Gleaming silver ridge along the front crossing knot strand
        (12, 19, S[6]), (13, 18, S[6]), (14, 17, S[6]), (15, 17, S[6]),
        (16, 16, S[6]), (17, 15, S[6]), (18, 14, S[5]),
        (13, 19, S[5]), (14, 18, S[5]), (15, 18, S[4]), (16, 17, S[5]),
    ):
        if (kx, ky) in t_pts:
            trunk.set(kx, ky, kcol)

    trunk.outline_4(S[0])

    # Add contact shadows under every root tip and dark hollow shadow between roots
    for (x, y) in trunk.px:
        if y >= 39 and y + 1 < h and (x, y + 1) not in trunk.px:
            shadow.set(x, y + 1, SH0)
    for hx, hy in ((12, 42), (12, 43), (13, 43), (18, 43), (19, 42), (19, 43)):
        if not trunk.has(hx, hy):
            shadow.set(hx, hy, SH0)

    # --- 3. Two Compact Tufts of Blue Leaves Crowning the Closed Knot ---
    left_tuft = build_leaf_tuft(
        w, h,
        puffs=[
            (8.5, 7.5, 4.2, 3.3),
            (6.0, 10.2, 3.3, 3.0),
            (11.2, 9.8, 3.2, 2.8),
            (8.8, 11.2, 3.4, 2.6),
        ],
        droop_tips=[(4, 14), (7, 15), (11, 13)],
        cx_ref=8.6,
        cy_ref=9.2,
    )

    right_tuft = build_leaf_tuft(
        w, h,
        puffs=[
            (22.5, 7.5, 4.2, 3.3),
            (19.8, 9.8, 3.2, 2.8),
            (25.0, 10.2, 3.3, 3.0),
            (22.2, 11.2, 3.4, 2.6),
        ],
        droop_tips=[(20, 13), (24, 15), (27, 14)],
        cx_ref=22.4,
        cy_ref=9.2,
    )

    # Cast tiny shadow from leaf tufts onto upper knot stems where they emerge
    for sx, sy in ((10, 14), (11, 14), (20, 14), (21, 14)):
        if trunk.has(sx, sy) and trunk.px[(sx, sy)] != hex_to_rgb(S[0]):
            trunk.set(sx, sy, S[2])

    shadow.composite_onto(canvas)
    trunk.composite_onto(canvas)
    left_tuft.composite_onto(canvas)
    right_tuft.composite_onto(canvas)

    return canvas.to_image()


def validate_sprite(sprite_id: str, img: Image.Image, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fan-of-keys", (48, 32), draw_fan_of_keys()),
        ("fa-ribbon-spool", (32, 32), draw_ribbon_spool()),
        ("fa-wishbone-tree", (32, 48), draw_wishbone_tree()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()