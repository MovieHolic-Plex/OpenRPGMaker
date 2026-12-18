import math
import os
import pathlib
import random
import sys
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


class Layer:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, rgba):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.img.putpixel((ix, iy), rgba)

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.img.getpixel((ix, iy))
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, rgba):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.px(x, y, rgba)

    def vline(self, x, y1, y2, rgba):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.px(x, y, rgba)

    def rect(self, x1, y1, x2, y2, rgba):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            for x in range(int(x1), int(x2) + 1):
                self.px(x, y, rgba)

    def line(self, x0, y0, x1, y1, rgba):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, rgba)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, rgba):
        self.draw.polygon([(int(x), int(y)) for x, y in pts], fill=rgba)

    def ellipse(self, x1, y1, x2, y2, rgba):
        cx = (x1 + x2) / 2.0
        cy = (y1 + y2) / 2.0
        rx = max(0.5, (x2 - x1) / 2.0 + 0.35)
        ry = max(0.5, (y2 - y1) / 2.0 + 0.35)
        for y in range(int(math.floor(y1)), int(math.ceil(y2)) + 1):
            for x in range(int(math.floor(x1)), int(math.ceil(x2)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, rgba)

    def outline4(self, outline_rgba, clip_top=0, clip_bottom=None):
        if clip_bottom is None:
            clip_bottom = self.h - 1
        to_set = []
        for y in range(max(0, clip_top), min(self.h, clip_bottom + 1)):
            for x in range(self.w):
                if self.get(x, y)[3] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        if self.get(x + dx, y + dy)[3] == 255:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.px(x, y, outline_rgba)

    def blit_onto(self, target):
        for y in range(self.h):
            for x in range(self.w):
                p = self.get(x, y)
                if p[3] == 255:
                    target.px(x, y, p)


def point_in_tri(px, py, ax, ay, bx, by, cx, cy):
    d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
    d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
    d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
    has_neg = (d1 < -0.01) or (d2 < -0.01) or (d3 < -0.01)
    has_pos = (d1 > 0.01) or (d2 > 0.01) or (d3 > 0.01)
    return not (has_neg and has_pos)


def build_paper_plane_sled():
    w, h = 48, 32
    base = Layer(w, h)

    # 1. Soft stepped contact shadow on ground (opaque palette shades only)
    base.ellipse(8, 26, 18, 30, col("asphalt", 1))
    base.ellipse(30, 26, 40, 30, col("asphalt", 1))
    base.ellipse(15, 25, 33, 29, col("asphalt", 1))
    base.ellipse(10, 27, 16, 29, col("ink", 0))
    base.ellipse(32, 27, 38, 29, col("ink", 0))
    base.ellipse(19, 26, 29, 28, col("asphalt", 0))

    # 2. Two blue sled runners + cross-brace chassis underneath
    runners = Layer(w, h)
    # Cross-brace connecting both runners beneath the paper keel
    runners.hline(14, 34, 23, col("blue", 3))
    runners.hline(14, 34, 24, col("blue", 1))

    # Left blue runner: main rail from under mid-wing forward to curled front scroll
    for y in range(17, 28):
        shift = (y - 17) // 4
        rx = 13 - shift
        runners.px(rx, y, col("blue", 4))
        runners.px(rx + 1, y, col("blue", 5))
        runners.px(rx + 2, y, col("blue", 3))
        if y >= 22:
            runners.px(rx + 3, y, col("blue", 2))

    # Left vertical & angled stanchion struts rising to support wing
    runners.vline(14, 16, 22, col("blue", 3))
    runners.vline(15, 16, 22, col("blue", 2))
    runners.line(12, 25, 16, 19, col("blue", 4))
    runners.line(13, 25, 17, 19, col("blue", 2))

    # Left runner curled sled scroll tip at front-left (x=8..12, y=21..27)
    runners.hline(9, 12, 26, col("blue", 4))
    runners.px(10, 26, col("blue", 5))
    runners.px(12, 26, col("blue", 2))
    runners.hline(8, 11, 25, col("blue", 4))
    runners.px(9, 25, col("blue", 5))
    runners.px(11, 25, col("blue", 2))
    for y in (23, 24):
        runners.px(8, y, col("blue", 5))
        runners.px(9, y, col("blue", 4))
        runners.px(10, y, col("blue", 2))
    runners.px(9, 22, col("blue", 5))
    runners.px(10, 22, col("blue", 4))
    runners.px(11, 22, col("blue", 3))
    runners.px(10, 21, col("blue", 5))
    runners.px(11, 21, col("blue", 4))

    # Right blue runner: main rail (shaded slightly darker from top-left light)
    for y in range(17, 28):
        shift = (y - 17) // 4
        rx = 33 + shift
        runners.px(rx, y, col("blue", 3))
        runners.px(rx + 1, y, col("blue", 4))
        runners.px(rx + 2, y, col("blue", 2))
        if y >= 22:
            runners.px(rx - 1, y, col("blue", 2))

    # Right stanchion struts
    runners.vline(33, 16, 22, col("blue", 3))
    runners.vline(34, 16, 22, col("blue", 1))
    runners.line(35, 25, 31, 19, col("blue", 3))
    runners.line(36, 25, 32, 19, col("blue", 1))

    # Right runner curled sled scroll tip at front-right (x=36..40, y=21..27)
    runners.hline(36, 39, 26, col("blue", 3))
    runners.px(37, 26, col("blue", 4))
    runners.px(39, 26, col("blue", 1))
    runners.hline(37, 40, 25, col("blue", 3))
    runners.px(38, 25, col("blue", 4))
    runners.px(40, 25, col("blue", 1))
    for y in (23, 24):
        runners.px(38, y, col("blue", 4))
        runners.px(39, y, col("blue", 3))
        runners.px(40, y, col("blue", 1))
    runners.px(37, 22, col("blue", 4))
    runners.px(38, 22, col("blue", 3))
    runners.px(39, 22, col("blue", 1))
    runners.px(37, 21, col("blue", 4))
    runners.px(38, 21, col("blue", 3))

    runners.outline4(col("blue", 0))
    runners.blit_onto(base)

    # 3. Oversized silver paper airplane (3/4 top-down, nose-forward at (24, 24..27))
    plane = Layer(w, h)
    lt = (3, 9)
    rt = (45, 9)
    lr = (16, 3)
    rr = (32, 3)
    cv = (24, 11)
    nose = (24, 23)

    # Central underside paper V-keel showing front/lower 3/4 depth
    plane.poly([(16, 17), (24, 26), (32, 17), (24, 19)], col("steel", 2))
    for y in range(17, 27):
        for x in range(16, 33):
            if plane.get(x, y)[3] == 255:
                if x < 24:
                    plane.px(x, y, col("steel", 3) if y - x < 3 else col("steel", 4))
                elif x == 24:
                    plane.px(x, y, col("steel", 5))
                else:
                    plane.px(x, y, col("steel", 1) if x - 24 > 3 else col("steel", 2))

    # Folded paper leading-edge front faces (2-3px cuff thickness beneath wings)
    for x in range(3, 25):
        y_top = int(round(9 + 14.0 * (x - 3) / 21.0))
        plane.px(x, y_top + 1, col("steel", 2))
        plane.px(x, y_top + 2, col("steel", 4) if x < 18 else col("steel", 3))
    for x in range(24, 46):
        y_top = int(round(9 + 14.0 * (45 - x) / 21.0))
        plane.px(x, y_top + 1, col("steel", 1))
        plane.px(x, y_top + 2, col("steel", 2))

    # Fill 4 top-plane folded triangles
    plane.poly([lt, lr, nose], col("coolwhite", 4))
    plane.poly([lr, cv, nose], col("steel", 2))
    plane.poly([cv, rr, nose], col("coolwhite", 4))
    plane.poly([rr, rt, nose], col("steel", 4))

    # Directional top-left lighting & metallic sheen across the 4 paper facets
    for y in range(2, 24):
        for x in range(2, 46):
            if point_in_tri(x, y, lt[0], lt[1], lr[0], lr[1], nose[0], nose[1]):
                band = x + y
                if 18 <= band <= 22 or 27 <= band <= 29:
                    plane.px(x, y, col("coolwhite", 5))
                elif x < 8:
                    plane.px(x, y, col("steel", 6))
                else:
                    plane.px(x, y, col("coolwhite", 4))
            elif point_in_tri(x, y, lr[0], lr[1], cv[0], cv[1], nose[0], nose[1]):
                # Left wall of deep central fold faces top-right (away from light)
                if x >= 22:
                    plane.px(x, y, col("steel", 1))
                elif x >= 20:
                    plane.px(x, y, col("steel", 2))
                else:
                    plane.px(x, y, col("steel", 3))
            elif point_in_tri(x, y, cv[0], cv[1], rr[0], rr[1], nose[0], nose[1]):
                # Right wall of deep central fold slopes up toward top-left light
                if x <= 25:
                    plane.px(x, y, col("steel", 2))
                elif x <= 27:
                    plane.px(x, y, col("steel", 6))
                else:
                    plane.px(x, y, col("coolwhite", 4))
            elif point_in_tri(x, y, rr[0], rr[1], rt[0], rt[1], nose[0], nose[1]):
                band = (48 - x) + y
                if 20 <= band <= 23:
                    plane.px(x, y, col("steel", 6))
                elif x > 39:
                    plane.px(x, y, col("steel", 3))
                elif x < 34:
                    plane.px(x, y, col("steel", 5))
                else:
                    plane.px(x, y, col("steel", 4))

    # Secondary dart-fold crease lines on outer wings
    plane.line(10, 6, 23, 22, col("steel", 5))
    plane.line(38, 6, 25, 22, col("steel", 3))

    # Crisp ridge highlights, leading edges, and deep central valley crease
    plane.line(lt[0], lt[1], lr[0], lr[1], col("coolwhite", 5))
    plane.line(rr[0], rr[1], rt[0], rt[1], col("steel", 5))
    plane.line(lt[0], lt[1], nose[0], nose[1], col("coolwhite", 5))
    plane.line(rt[0], rt[1], nose[0], nose[1], col("steel", 5))
    plane.line(lr[0], lr[1], cv[0], cv[1], col("steel", 3))
    plane.line(cv[0], cv[1], rr[0], rr[1], col("coolwhite", 5))
    plane.line(lr[0], lr[1], nose[0], nose[1], col("coolwhite", 5))
    plane.line(rr[0], rr[1], nose[0], nose[1], col("coolwhite", 5))

    # Deep central fold crease line
    plane.vline(24, 11, 20, col("steel", 0))
    plane.vline(24, 21, 22, col("steel", 1))
    plane.px(24, 23, col("coolwhite", 5))

    plane.outline4(col("steel", 0))
    # Sharpen wingtips & nose prow
    plane.px(1, 9, col("steel", 0))
    plane.px(2, 9, col("coolwhite", 5))
    plane.px(47, 9, col("steel", 0))
    plane.px(46, 9, col("steel", 4))

    plane.blit_onto(base)
    return base.img


def build_thundercloud_bass():
    w, h = 32, 48
    base = Layer(w, h)

    # 1. Soft stepped contact shadow under stand & endpin
    base.ellipse(5, 42, 26, 46, col("asphalt", 1))
    base.ellipse(8, 43, 23, 45, col("ink", 0))

    # 2. Rear/base of forked wooden stand + upper neck fork yoke
    stand_back = Layer(w, h)
    # Central floor hub & 3/4 splayed base legs
    stand_back.rect(13, 40, 18, 42, col("wood", 3))
    stand_back.hline(13, 18, 40, col("wood", 4))
    # Left splayed leg (top plane + front face)
    stand_back.line(13, 41, 7, 44, col("wood", 5))
    stand_back.line(13, 42, 7, 45, col("wood", 2))
    stand_back.px(6, 44, col("wood", 4))
    # Right splayed leg
    stand_back.line(18, 41, 24, 44, col("wood", 4))
    stand_back.line(18, 42, 24, 45, col("wood", 1))
    stand_back.px(25, 44, col("wood", 3))
    # Rear spine post peeking behind neck heel & upper Y-fork yoke (y=14..18)
    stand_back.rect(15, 16, 16, 20, col("wood", 2))
    stand_back.hline(10, 21, 16, col("wood", 3))
    stand_back.hline(11, 20, 17, col("wood", 2))
    # Upper fork prongs cradling the neck
    stand_back.rect(9, 14, 10, 16, col("wood", 4))
    stand_back.px(9, 14, col("wood", 6))
    stand_back.rect(21, 14, 22, 16, col("wood", 3))
    stand_back.px(21, 14, col("wood", 5))

    stand_back.outline4(col("wood", 0))
    stand_back.blit_onto(base)

    # 3. Metallic endpin resting on floor between stand feet
    endpin = Layer(w, h)
    endpin.vline(15, 38, 44, col("steel", 5))
    endpin.vline(16, 38, 44, col("steel", 2))
    endpin.hline(15, 16, 45, col("steel", 1))
    endpin.outline4(col("steel", 0))
    endpin.blit_onto(base)

    # 4. Three-lobed storm-blue acoustic double bass body
    body = Layer(w, h)
    # Full 3-lobed body silhouette (upper lobe + lower-left lobe + lower-right lobe)
    top_mask = set()
    front_mask = set()

    for y in range(17, 41):
        for x in range(4, 28):
            # Lobe 1: Upper central cloud lobe
            in_u_top = ((x - 15.5) / 7.2) ** 2 + ((y - 22.0) / 4.8) ** 2 <= 1.0
            in_u_front = ((x - 15.5) / 7.2) ** 2 + ((y - 24.8) / 4.6) ** 2 <= 1.0
            # Lobe 2: Lower-left cloud lobe
            in_l_top = ((x - 10.2) / 5.7) ** 2 + ((y - 31.8) / 6.3) ** 2 <= 1.0
            in_l_front = ((x - 10.2) / 5.7) ** 2 + ((y - 33.8) / 5.3) ** 2 <= 1.0
            # Lobe 3: Lower-right cloud lobe
            in_r_top = ((x - 20.8) / 5.7) ** 2 + ((y - 31.8) / 6.3) ** 2 <= 1.0
            in_r_front = ((x - 20.8) / 5.7) ** 2 + ((y - 33.8) / 5.3) ** 2 <= 1.0

            if in_u_top or in_l_top or in_r_top or in_u_front or in_l_front or in_r_front:
                # Carve distinct bottom cleft so the 3 lobes count cleanly (1 top, 2 bottom)
                if y >= 38 and 15 <= x <= 16:
                    continue
                if y >= 39 and 14 <= x <= 17:
                    continue
                top_mask.add((x, y))
                if in_u_front or in_l_front or in_r_front:
                    front_mask.add((x, y))

    # Shade 3/4 top rib/arch plane vs front storm-cloud soundboard face
    for x, y in top_mask:
        if (x, y) not in front_mask:
            # 3/4 Top rib plane (clearly visible top thickness of all 3 cloud lobes)
            if x < 12:
                body.px(x, y, col("blue", 5))
            elif x < 17:
                body.px(x, y, col("tile", 6))
            elif x < 22:
                body.px(x, y, col("tile", 4))
            else:
                body.px(x, y, col("tile", 3))
        else:
            # Front soundboard face with billowing storm-cloud volume
            dist_tl = math.hypot(x - 10.0, y - 24.0)
            if (x, y - 1) in top_mask and (x, y - 1) not in front_mask:
                # Purfling rim separating top rib plane from front face
                body.px(x, y, col("tile", 6) if x < 18 else col("tile", 4))
            elif dist_tl < 4.5:
                body.px(x, y, col("blue", 4))
            elif dist_tl < 8.0 or (x < 11 and y < 33):
                body.px(x, y, col("tile", 4))
            elif x < 17 and y < 36:
                body.px(x, y, col("tile", 3))
            elif x < 22 and y < 36:
                body.px(x, y, col("tile", 2))
            else:
                body.px(x, y, col("blue", 1) if x > 21 else col("tile", 1))

    # Cloud-billow contour accents where upper lobe meets the two lower lobes
    body.line(9, 27, 12, 28, col("tile", 2))
    body.line(22, 27, 19, 28, col("tile", 1))
    body.line(7, 30, 10, 29, col("blue", 5))
    body.px(15, 36, col("tile", 1))
    body.px(16, 36, col("blue", 1))

    # Classic acoustic f-holes on lower-left and lower-right cloud lobes
    for fx, hi_dx in ((9, 1), (22, -1)):
        body.vline(fx, 30, 34, col("ink", 0))
        body.px(fx + hi_dx, 29, col("ink", 0))
        body.px(fx - hi_dx, 35, col("ink", 0))
        body.px(fx - hi_dx, 32, col("ink", 0))
        body.vline(fx + hi_dx, 31, 33, col("tile", 5) if fx < 16 else col("tile", 4))

    # Tailpiece at bottom center
    body.rect(14, 35, 17, 37, col("navy", 1))
    body.hline(14, 17, 35, col("yellow", 4))

    # 3D raised bridge projecting forward in 3/4 perspective + cast shadow
    body.hline(14, 18, 33, col("blue", 1))
    body.hline(13, 18, 31, col("cream", 5))
    body.px(13, 32, col("yellow", 3))
    body.px(14, 32, col("yellow", 3))
    body.px(17, 32, col("yellow", 2))
    body.px(18, 32, col("yellow", 2))

    # Taut bass strings over the body soundboard
    for sx, s_idx in ((13, 4), (15, 4), (18, 3)):
        body.vline(sx, 22, 34, col("coolwhite", s_idx))
        body.px(sx, 31, col("coolwhite", 5))

    body.outline4(col("blue", 0))
    body.blit_onto(base)

    # 5. Front lower forked cradle arms of the wooden stand wrapping around body
    fork_front = Layer(w, h)
    # Left fork arm curving up around lower-left cloud lobe
    fork_front.rect(3, 32, 4, 36, col("wood", 4))
    fork_front.hline(3, 4, 31, col("wood", 6))
    fork_front.px(3, 32, col("wood", 5))
    fork_front.line(4, 36, 9, 40, col("wood", 4))
    fork_front.line(4, 37, 10, 40, col("wood", 2))
    fork_front.hline(10, 13, 40, col("wood", 3))

    # Right fork arm curving up around lower-right cloud lobe
    fork_front.rect(27, 32, 28, 36, col("wood", 3))
    fork_front.hline(27, 28, 31, col("wood", 5))
    fork_front.px(27, 32, col("wood", 4))
    fork_front.line(27, 36, 22, 40, col("wood", 3))
    fork_front.line(27, 37, 21, 40, col("wood", 1))
    fork_front.hline(18, 21, 40, col("wood", 2))

    fork_front.outline4(col("wood", 0))
    fork_front.blit_onto(base)

    # 6. Thick gold neck bent dramatically into a jagged 3D lightning bolt
    neck = Layer(w, h)
    # Scroll headstock & 4 tuning pegs at top (y=2..6)
    neck.rect(12, 2, 16, 5, col("yellow", 4))
    neck.hline(13, 15, 2, col("yellow", 5))
    neck.px(10, 3, col("yellow", 5))
    neck.px(11, 3, col("yellow", 4))
    neck.px(10, 5, col("yellow", 5))
    neck.px(11, 5, col("yellow", 4))
    neck.px(17, 3, col("yellow", 4))
    neck.px(18, 3, col("yellow", 3))
    neck.px(17, 5, col("yellow", 4))
    neck.px(18, 5, col("yellow", 3))

    # Segment 1: zigs down-right to sharp right lightning barb at (23, 10)
    neck.poly([(12, 5), (16, 5), (23, 10), (18, 11)], col("yellow", 3))
    # Segment 2: zags sharply down-left across center to left lightning barb at (8, 14)
    neck.poly([(18, 9), (23, 10), (13, 15), (8, 14)], col("yellow", 3))
    # Segment 3: shoots down-right into the fingerboard heel on upper cloud lobe
    neck.poly([(8, 14), (13, 14), (18, 19), (14, 20)], col("yellow", 3))
    neck.rect(14, 19, 17, 21, col("yellow", 3))

    # 3/4 top-down bevel & block thickness shading on the solid gold lightning bolt
    neck_pts = [
        (x, y)
        for y in range(1, 24)
        for x in range(6, 26)
        if neck.get(x, y)[3] == 255
    ]
    top_free = {(x, y) for x, y in neck_pts if neck.get(x, y - 1)[3] == 0}
    left_free = {(x, y) for x, y in neck_pts if neck.get(x - 1, y)[3] == 0}
    bot_free = {(x, y) for x, y in neck_pts if neck.get(x, y + 1)[3] == 0}
    right_free = {(x, y) for x, y in neck_pts if neck.get(x + 1, y)[3] == 0}

    for x, y in neck_pts:
        if (x, y) in top_free and (x, y) in left_free:
            neck.px(x, y, col("yellow", 5))
        elif (x, y) in top_free:
            neck.px(x, y, col("yellow", 5) if x < 18 else col("yellow", 4))
        elif (x, y) in bot_free:
            neck.px(x, y, col("yellow", 1))
        elif (x, y) in right_free:
            neck.px(x, y, col("yellow", 2))
        elif (x, y) in left_free:
            neck.px(x, y, col("yellow", 4))
        elif (x, y - 1) in top_free:
            neck.px(x, y, col("yellow", 4))

    # Scroll spiral detail on headstock
    neck.px(14, 4, col("yellow", 1))
    neck.px(15, 3, col("yellow", 5))

    neck.outline4(col("yellow", 0))
    neck.blit_onto(base)

    return base.img


def build_bottomless_pocket_hamper():
    w, h = 32, 32
    base = Layer(w, h)

    # 1. Soft stepped contact shadow under flat leather gusset base
    base.ellipse(6, 27, 25, 30, col("asphalt", 1))
    base.ellipse(8, 28, 23, 29, col("ink", 0))

    # 2. Flat leather gusset (narrower 18px flat standing base + flaring accordion sides)
    gusset = Layer(w, h)
    # Flat leather bottom base platform (x=8..23 interior -> x=7..24 with outline = 18px wide)
    gusset.rect(8, 24, 23, 27, col("cha", 3))
    gusset.hline(9, 22, 28, col("cha", 2))
    for x in range(8, 24):
        # Top-facing flat leather flange ledge
        gusset.px(x, 24, col("cha", 6) if x < 14 else (col("cha", 5) if x < 19 else col("cha", 4)))
        gusset.px(x, 25, col("cha", 5) if x < 14 else (col("cha", 4) if x < 19 else col("cha", 3)))
        # Vertical front thickness of flat leather base
        gusset.px(x, 26, col("cha", 4) if x < 13 else (col("cha", 3) if x < 19 else col("cha", 2)))
        gusset.px(x, 27, col("cha", 3) if x < 13 else (col("cha", 2) if x < 19 else col("cha", 1)))
    for x in range(9, 23):
        gusset.px(x, 28, col("cha", 2) if x < 16 else col("cha", 1))

    # Left & right leather side-gusset panels flaring out to 28px wide mouth (x=2..29)
    gusset.poly([(3, 9), (7, 8), (10, 24), (8, 25)], col("cha", 4))
    gusset.poly([(24, 8), (28, 9), (23, 25), (21, 24)], col("cha", 2))

    # Shade side leather gussets with 3/4 top rim folds & accordion creases
    for y in range(8, 25):
        for x in range(3, 11):
            if gusset.get(x, y)[3] == 255:
                if y <= 10:
                    gusset.px(x, y, col("cha", 6) if x <= 5 else col("cha", 5))
                elif y in (14, 18, 22):
                    gusset.px(x, y, col("cha", 2))
                elif y in (15, 19):
                    gusset.px(x, y, col("cha", 5))
                else:
                    gusset.px(x, y, col("cha", 4))
        for x in range(21, 29):
            if gusset.get(x, y)[3] == 255:
                if y <= 10:
                    gusset.px(x, y, col("cha", 5) if x <= 26 else col("cha", 4))
                elif y in (14, 18, 22):
                    gusset.px(x, y, col("cha", 1))
                elif y in (15, 19):
                    gusset.px(x, y, col("cha", 3))
                else:
                    gusset.px(x, y, col("cha", 2))

    gusset.outline4(col("cha", 0))
    gusset.blit_onto(base)

    # 3. Rear velvet mouth rim & pitch-dark "bottomless" open cavity (y=6..15, x=4..27)
    mouth_back = Layer(w, h)
    mouth_back.ellipse(5, 6, 26, 14, col("teal", 3))
    for x in range(5, 27):
        for y in range(6, 10):
            if mouth_back.get(x, y)[3] == 255:
                mouth_back.px(x, y, col("teal", 4) if x < 16 else col("teal", 3))
    # Deep bottomless void inside the open pocket mouth
    mouth_back.ellipse(5, 8, 26, 15, col("navy", 0))
    mouth_back.ellipse(6, 8, 25, 15, col("ink", 0))
    mouth_back.outline4(col("teal", 0), clip_top=5, clip_bottom=11)
    mouth_back.blit_onto(base)

    # 4. Rolled red blanket emerging upright from the center of the wide dark mouth
    blanket = Layer(w, h)
    # Cylindrical wool body sinking down into the pocket mouth (x=10..21, y=5..15)
    for y in range(5, 16):
        for x in range(10, 22):
            if x == 10:
                blanket.px(x, y, col("red", 3))
            elif x in (11, 12):
                blanket.px(x, y, col("red", 4))
            elif x == 13:
                blanket.px(x, y, col("red", 5))
            elif x in (14, 15):
                blanket.px(x, y, col("red", 4))
            elif x in (16, 17):
                blanket.px(x, y, col("red", 3))
            elif x == 18:
                # Vertical outer blanket-flap edge seam
                blanket.px(x, y, col("red", 1))
            elif x == 19:
                blanket.px(x, y, col("red", 2))
            else:
                blanket.px(x, y, col("red", 1))

    # Cream blanket-trim stitches along the vertical rolled flap edge & soft cloth folds
    for sy in (8, 9, 12):
        blanket.px(17, sy, col("cream", 4))
    blanket.hline(11, 14, 11, col("red", 3))
    blanket.hline(15, 17, 12, col("red", 2))

    # 3/4 Top circular spiral end of the rolled blanket (x=10..21, y=2..7)
    blanket.ellipse(10, 2, 21, 7, col("red", 4))
    # Top-left bright wool rim & bottom-right separation lip
    for x in range(11, 18):
        if blanket.get(x, 2)[3] == 255:
            blanket.px(x, 2, col("red", 5))
    blanket.hline(12, 19, 7, col("red", 2))
    blanket.px(18, 7, col("red", 1))

    # Crisp spiral swirl groove + cream/highlight wool ridges on top plane
    spiral_dark = [
        (18, 6), (19, 5), (19, 4), (18, 3), (16, 3), (14, 3),
        (12, 4), (13, 5), (15, 5), (17, 5), (16, 4), (15, 4),
    ]
    for sx, sy in spiral_dark:
        blanket.px(sx, sy, col("red", 0) if sy == 4 else col("red", 1))

    spiral_light = [
        (13, 2), (14, 2), (15, 2), (17, 2),
        (11, 4), (12, 3), (14, 4), (13, 6), (14, 6), (16, 6), (18, 5),
    ]
    for sx, sy in spiral_light:
        blanket.px(sx, sy, col("red", 5))
    # Woven cream edge dots tracing the spiral roll
    blanket.px(16, 2, col("cream", 4))
    blanket.px(11, 3, col("cream", 4))
    blanket.px(15, 6, col("cream", 4))

    blanket.outline4(col("red", 0))
    blanket.blit_onto(base)

    # 5. Giant plush velvet patch pocket front face (overlapping lower blanket & resting on gusset)
    pocket = Layer(w, h)
    for x in range(5, 27):
        # Forward-curving 3/4 open mouth rim (wider at top x=5..26, dipping to y=14 in front)
        y_top = int(round(11.0 + 3.0 * math.sin(math.pi * (x - 5) / 21.0)))

        # Tapering patch-pocket sides & 5-sided pointed shield bottom sitting on leather base
        if x < 9:
            y_bot = int(round(13.0 + (23.0 - 13.0) * (x - 5) / 4.0))
        elif x <= 15:
            y_bot = int(round(23.0 + 2.0 * (x - 9) / 6.0))
        elif x <= 16:
            y_bot = 25
        elif x <= 22:
            y_bot = int(round(23.0 + 2.0 * (22 - x) / 6.0))
        else:
            y_bot = int(round(13.0 + (23.0 - 13.0) * (26 - x) / 4.0))

        for y in range(y_top, y_bot + 1):
            if y == y_top:
                # Plush rolled velvet welt highlight
                pocket.px(x, y, col("teal", 5) if x < 16 else (col("teal", 4) if x < 22 else col("teal", 3)))
            elif y == y_top + 1:
                pocket.px(x, y, col("teal", 3) if x < 17 else col("teal", 2))
            elif y == y_top + 2:
                # Under-welt horizontal tailored seam crease
                pocket.px(x, y, col("teal", 1))
            else:
                # Plush velvet grazing sheen on upper-left bulge, deep shadow on lower-right
                d_sheen = math.hypot(x - 10.5, y - 18.0)
                if d_sheen < 2.3:
                    pocket.px(x, y, col("teal", 4))
                elif d_sheen < 5.0:
                    pocket.px(x, y, col("teal", 3))
                elif x > 18 or y >= y_bot - 1:
                    pocket.px(x, y, col("teal", 1))
                else:
                    pocket.px(x, y, col("teal", 2))

    # Tailored patch-pocket dashed top-stitching inside angled sides & pointed shield bottom
    stitches_lit = [(7, 15), (8, 18), (9, 21), (11, 23), (14, 24)]
    stitches_shd = [(17, 24), (20, 23), (22, 21), (23, 18), (24, 15)]
    for sx, sy in stitches_lit:
        pocket.px(sx, sy, col("cream", 4))
    for sx, sy in stitches_shd:
        pocket.px(sx, sy, col("cream", 2))

    # Brass reinforcement rivets at the flaring mouth corners
    pocket.px(6, 12, col("yellow", 5))
    pocket.px(25, 12, col("yellow", 4))

    pocket.outline4(col("teal", 0))
    pocket.blit_onto(base)

    return base.img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-paper-plane-sled", (48, 32), build_paper_plane_sled()),
        ("fa-thundercloud-bass", (32, 48), build_thundercloud_bass()),
        ("fa-bottomless-pocket-hamper", (32, 32), build_bottomless_pocket_hamper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()