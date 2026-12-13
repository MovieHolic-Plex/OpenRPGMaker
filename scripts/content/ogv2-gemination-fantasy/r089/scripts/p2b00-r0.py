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
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2e2"][:5] + ["#eef2f2"],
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
PALETTE_HEX["coolwhite"] = ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"]


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


class PixelCanvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and color is not None:
            self.img.putpixel((x, y), color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.draw.rectangle([x0, y0, x1, y1], fill=fill)
        if outline is not None:
            self.draw.rectangle([x0, y0, x1, y1], outline=outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        color: tuple[int, int, int, int],
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, color)

    def draw_masked(
        self,
        mask_fn,
        fill_fn,
        outline_fn,
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if not mask_fn(x, y):
                    continue
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if nx < 0 or nx >= self.w or ny < 0 or ny >= self.h or not mask_fn(nx, ny):
                        is_edge = True
                        break
                if is_edge:
                    col = outline_fn(x, y) if callable(outline_fn) else outline_fn
                else:
                    col = fill_fn(x, y) if callable(fill_fn) else fill_fn
                self.px(x, y, col)


def draw_pineapple(cv: PixelCanvas, cx: int, cy: int, tilt: int) -> None:
    # Leafy green crown fanning out above the golden pineapple body
    # Back / dark silhouette of spiky leaves first
    leaves = [
        (cx - 1, cy - 3, cx - 4, cy - 5, 2, 4),
        (cx + 1, cy - 3, cx + 4, cy - 5, 1, 3),
        (cx - 1, cy - 4, cx - 3, cy - 8, 3, 5),
        (cx + 1, cy - 4, cx + 3, cy - 8, 2, 4),
        (cx, cy - 4, cx + tilt, cy - 10, 4, 6),
    ]
    # Outline layer for crown
    crown_pts = []
    for x0, y0, x1, y1, s_dark, s_bright in leaves:
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            t = i / steps
            lx = int(round(x0 + dx * t))
            ly = int(round(y0 + dy * t - 0.7 * math.sin(t * math.pi)))
            crown_pts.append((lx, ly, s_dark if t < 0.35 else s_bright, t))

    for lx, ly, _, _ in crown_pts:
        for ox, oy in ((lx - 1, ly), (lx + 1, ly), (lx, ly - 1), (lx, ly + 1)):
            cv.px(ox, oy, C("foliage", 0))

    # Base leaf cluster core
    for bx in range(cx - 2, cx + 3):
        cv.px(bx, cy - 4, C("foliage", 2))
        cv.px(bx, cy - 5, C("foliage", 3 if bx <= cx else 2))

    # Crisp interior leaf blades
    for lx, ly, shade, t in crown_pts:
        col = C("foliage", shade)
        if t > 0.75 and shade >= 5:
            col = C("foliage", 6)
        cv.px(lx, ly, col)

    # Plump pineapple body (3/4 oval) with diamond pip crosshatch
    def body_mask(x: int, y: int) -> bool:
        return ((x - cx) / 3.6) ** 2 + ((y - cy) / 4.4) ** 2 <= 1.0

    def body_fill(x: int, y: int):
        dx = x - cx
        dy = y - cy
        # Top-left lighting + pineapple scale texture
        is_pip = ((x + y) % 2 == 0)
        if dx <= -1 and dy <= -1:
            return C("yellow", 5 if not is_pip else 4)
        if dx + dy <= 0:
            return C("orange", 3) if is_pip else C("yellow", 4)
        if dx + dy <= 2:
            return C("orange", 2) if is_pip else C("yellow", 3)
        return C("yellow", 1 if is_pip else 2)

    cv.draw_masked(body_mask, body_fill, C("yellow", 0), cx - 5, cy - 5, cx + 5, cy + 5)
    # Bright top-left highlight scale
    cv.px(cx - 1, cy - 2, C("yellow", 5))
    cv.px(cx, cy - 3, C("yellow", 5))


def build_hammock_fruit_bin() -> Image.Image:
    cv = PixelCanvas(48, 32)

    # 1. Soft opaque contact shadows under oak supports & sling center
    cv.fill_ellipse(6.0, 28.2, 5.2, 1.9, C("asphalt", 1))
    cv.fill_ellipse(6.0, 28.2, 3.6, 1.2, C("asphalt", 0))
    cv.fill_ellipse(41.0, 28.2, 5.2, 1.9, C("asphalt", 1))
    cv.fill_ellipse(41.0, 28.2, 3.6, 1.2, C("asphalt", 0))
    cv.fill_ellipse(23.5, 28.5, 13.0, 2.0, C("asphalt", 1))
    cv.fill_ellipse(23.5, 28.5, 9.0, 1.2, C("asphalt", 0))

    # Helper for striped canvas color along x
    def is_red_stripe(x: int, y: int) -> bool:
        # Subtle inward curve near gathered ends
        shift = 0
        if x < 16 and y > 18:
            shift = -1
        elif x > 31 and y > 18:
            shift = 1
        return ((x + shift + 2) % 5) in (0, 1)

    # 2. Oak support base skids (3/4 depth blocks)
    def draw_oak_support(x_base: int, post_x0: int, is_left: bool) -> None:
        # Base skid: x_base..x_base+8, y=23..28 with beveled corners
        def skid_mask(x: int, y: int) -> bool:
            if not (x_base <= x <= x_base + 8 and 23 <= y <= 28):
                return False
            if (x in (x_base, x_base + 8)) and (y in (23, 28)):
                return False
            return True

        def skid_fill(x: int, y: int):
            rel_x = x - x_base
            if y <= 25:
                # 3/4 top plane of skid
                if rel_x <= 3 and y == 24:
                    return C("wood", 6 if is_left else 5)
                return C("wood", 5 if rel_x <= 5 else 4)
            # Front vertical face of skid
            if rel_x <= 3:
                return C("wood", 4 if is_left else 3)
            if rel_x <= 5:
                return C("wood", 3)
            return C("wood", 2 if is_left else 1)

        cv.draw_masked(skid_mask, skid_fill, C("wood", 0), x_base, 23, x_base + 8, 28)

        # Inner angled brace
        bx0 = post_x0 + 5 if is_left else post_x0 - 2
        for i in range(4):
            by = 20 + i
            bx = (post_x0 + 5 + (i // 2)) if is_left else (post_x0 - 1 - (i // 2))
            cv.px(bx, by, C("wood", 3 if is_left else 2))
            cv.px(bx + (1 if is_left else -1), by, C("wood", 0))
        cv.px(bx0, 19, C("wood", 0))

        # Short sturdy vertical oak post: post_x0..post_x0+5 (width 6), y=6..25
        px1 = post_x0 + 5
        cv.rect(post_x0, 6, px1, 25, fill=C("wood", 3), outline=C("wood", 0))
        # Clear corner pixels on top cap for crisp 3/4 block feel
        # 3/4 Top square plane of post: y=7..9
        for y in range(7, 10):
            for x in range(post_x0 + 1, px1):
                rx = x - (post_x0 + 1)
                if y == 7 and rx <= 2:
                    cv.px(x, y, C("wood", 6))
                elif rx <= 2:
                    cv.px(x, y, C("wood", 5))
                else:
                    cv.px(x, y, C("wood", 4))
        # Front top ridge at y=10
        cv.px(post_x0 + 1, 10, C("wood", 6 if is_left else 5))
        cv.px(post_x0 + 2, 10, C("wood", 5))
        cv.px(post_x0 + 3, 10, C("wood", 4))
        cv.px(post_x0 + 4, 10, C("wood", 3 if is_left else 2))

        # Front vertical face of oak post: y=11..24 with wood grain
        for y in range(11, 25):
            cv.px(post_x0 + 1, y, C("wood", 5 if is_left else 4))
            cv.px(post_x0 + 2, y, C("wood", 4 if (y % 5 != 0) else 3))
            cv.px(post_x0 + 3, y, C("wood", 3 if (y % 6 != 2) else 2))
            cv.px(post_x0 + 4, y, C("wood", 2 if is_left else 1))
        # Base join seam
        cv.hline(post_x0 + 1, px1 - 1, 25, C("wood", 1))

    draw_oak_support(2, 3, True)
    draw_oak_support(37, 38, False)

    # 3. Recessed interior back trough of the striped canvas sling (x=10..37)
    for x in range(10, 38):
        u = (x - 23.5) / 13.5
        y_back = int(round(12.2 - 3.2 * (u * u)))
        red_st = is_red_stripe(x, y_back)
        cv.px(x, y_back, C("red", 0) if red_st else C("cream", 0))
        for y in range(y_back + 1, 20):
            rs = is_red_stripe(x, y)
            depth = y - y_back
            if rs:
                cv.px(x, y, C("red", 2 if depth <= 2 else 1))
            else:
                cv.px(x, y, C("cream", 3 if depth == 1 else (2 if depth <= 3 else 1)))

    # 4. Three yellow pineapples nestled inside, poking leafy crowns above front fold
    draw_pineapple(cv, 15, 14, -1)
    draw_pineapple(cv, 32, 14, 1)
    draw_pineapple(cv, 24, 15, 0)

    # 5. Low front fold & sagging fruit-filled canvas belly (x=10..37)
    for x in range(10, 38):
        u = (x - 23.5) / 13.5
        y_top = int(round(17.2 - 6.2 * (u * u)))
        y_bot = int(round(26.2 - 11.0 * (u * u)))
        if y_bot <= y_top + 1:
            y_bot = y_top + 2

        right_shade = 1 if x > 31 else 0
        for y in range(y_top, y_bot + 1):
            rs = is_red_stripe(x, y)
            ramp = "red" if rs else "cream"
            if y == y_top or y == y_bot:
                cv.px(x, y, C(ramp, 0))
            elif y == y_top + 1:
                # Top plane of rolled low front fold catching top-left light
                idx = (5 - right_shade) if rs else (6 - right_shade)
                cv.px(x, y, C(ramp, idx))
            elif y == y_top + 2:
                idx = (4 - right_shade) if rs else (5 - right_shade)
                cv.px(x, y, C(ramp, idx))
            elif y == y_top + 3 and (y_bot - y_top >= 5):
                # Distinct under-fold crease shadow
                cv.px(x, y, C(ramp, 2 if not right_shade else 1))
            else:
                # Curved lower belly shading
                frac = (y - (y_top + 3)) / max(1, (y_bot - (y_top + 3)))
                if rs:
                    idx = 3 if frac < 0.45 else (2 if frac < 0.8 else 1)
                else:
                    idx = 4 if frac < 0.4 else (3 if frac < 0.75 else 2)
                idx = max(1, idx - right_shade)
                cv.px(x, y, C(ramp, idx))

    # 6. Steel rings & straw rope clews tying sling ends to the short oak posts
    # Left ring & rope
    cv.rect(8, 9, 9, 12, fill=C("steel", 3), outline=C("steel", 0))
    cv.px(8, 10, C("steel", 5))
    cv.px(9, 10, C("straw", 4))
    cv.px(10, 10, C("straw", 4))
    cv.px(10, 11, C("straw", 3))
    cv.px(10, 12, C("straw", 2))
    cv.px(9, 9, C("straw", 0))
    cv.px(10, 9, C("straw", 0))
    cv.px(10, 13, C("straw", 0))

    # Right ring & rope
    cv.rect(38, 9, 39, 12, fill=C("steel", 3), outline=C("steel", 0))
    cv.px(38, 10, C("steel", 5))
    cv.px(37, 10, C("straw", 3))
    cv.px(37, 11, C("straw", 2))
    cv.px(37, 12, C("straw", 1))
    cv.px(38, 9, C("straw", 0))
    cv.px(37, 9, C("straw", 0))
    cv.px(37, 13, C("straw", 0))

    return cv.img


def build_salvaged_bathtub_bass_drum() -> Image.Image:
    cv = PixelCanvas(48, 32)

    # 1. Soft opaque contact shadow under wedges and sideways tub belly
    cv.fill_ellipse(23.5, 28.6, 19.2, 2.2, C("asphalt", 1))
    cv.fill_ellipse(23.5, 28.6, 15.0, 1.3, C("asphalt", 0))

    # 2. Timber wedges cradling the sideways green copper bathtub (left & right)
    def left_wedge_mask(x: int, y: int) -> bool:
        if not (5 <= x <= 16 and 20 <= y <= 29):
            return False
        # Outer chock rises higher on left, slopes inward under tub
        top_y = 20 + max(0, (x - 7) // 2)
        bot_y = 28 if x < 8 else 29
        if x == 5 and y in (20, 28):
            return False
        return top_y <= y <= bot_y

    def left_wedge_fill(x: int, y: int):
        top_y = 20 + max(0, (x - 7) // 2)
        if y <= top_y + 2:
            # 3/4 angled top bevel of timber wedge
            return C("floorwood", 5 if x <= 9 else 4)
        if y == top_y + 3:
            return C("floorwood", 4)
        # Front end-grain & timber side
        return C("floorwood", 3 if (x + y) % 4 != 0 else 2)

    cv.draw_masked(left_wedge_mask, left_wedge_fill, C("wood", 0), 5, 20, 16, 29)

    def right_wedge_mask(x: int, y: int) -> bool:
        if not (31 <= x <= 42 and 20 <= y <= 29):
            return False
        top_y = 20 + max(0, (40 - x) // 2)
        bot_y = 28 if x > 39 else 29
        if x == 42 and y in (20, 28):
            return False
        return top_y <= y <= bot_y

    def right_wedge_fill(x: int, y: int):
        top_y = 20 + max(0, (40 - x) // 2)
        if y <= top_y + 2:
            # Inward sloped top catches top-left light
            return C("floorwood", 4 if x <= 38 else 3)
        return C("floorwood", 2 if x <= 37 else 1)

    cv.draw_masked(right_wedge_mask, right_wedge_fill, C("wood", 0), 31, 20, 42, 29)

    # 3. Sideways Green Copper Bathtub Body (3/4 rounded barrel top plane + side walls)
    # Rear rounded tub contour centered at (23.5, 11.8) joining front oval mouth at (23.5, 19.2)
    def tub_body_mask(x: int, y: int) -> bool:
        in_back = ((x - 23.5) / 17.6) ** 2 + ((y - 11.6) / 7.6) ** 2 <= 1.0
        in_front = ((x - 23.5) / 19.5) ** 2 + ((y - 19.2) / 8.3) ** 2 <= 1.0
        if in_back or in_front:
            return True
        # Tangential bridge between rear barrel and front mouth
        if 11 <= y <= 19:
            t = (y - 11.6) / (19.2 - 11.6)
            t = max(0.0, min(1.0, t))
            rx_t = 17.6 + t * (19.5 - 17.6)
            if abs(x - 23.5) <= rx_t:
                return True
        return False

    def tub_body_fill(x: int, y: int):
        # Cylindrical 3/4 top-left lit verdigris green copper
        dx = (x - 23.5) / 19.0
        # Specular verdigris gleam along upper-left barrel crown
        if 5 <= y <= 7 and -0.58 <= dx <= 0.22:
            return C("teal", 5 if (y == 6 and -0.45 <= dx <= 0.08) else 4)
        if 5 <= y <= 9 and -0.75 <= dx <= 0.45:
            # Subtle hammered patina mottling
            if (x * 3 + y * 5) % 11 == 0:
                return C("green", 4)
            return C("teal", 4 if dx < 0.1 else 3)
        # Copper seam ribs on top plane
        if x in (15, 32) and 5 <= y <= 11:
            return C("teal", 2)
        if dx < -0.55:
            return C("teal", 3 if y < 16 else 2)
        if dx > 0.55:
            return C("teal", 1 if y > 13 else 2)
        return C("teal", 3 if y <= 11 else 2)

    cv.draw_masked(tub_body_mask, tub_body_fill, C("teal", 0), 3, 3, 44, 28)

    # 4. Wide Oval Rolled Rim & Taut Cream Drumskin covering the bathtub mouth
    cx, cy = 23.5, 19.2
    rx_rim, ry_rim = 19.0, 8.0
    rx_skin, ry_skin = 16.8, 6.2

    def rim_mask(x: int, y: int) -> bool:
        return ((x - cx) / rx_rim) ** 2 + ((y - cy) / ry_rim) ** 2 <= 1.0

    def rim_fill(x: int, y: int):
        dx = (x - cx) / rx_rim
        dy = (y - cy) / ry_rim
        # Rolled green copper lip gleaming around the drumskin
        light = -dx * 0.55 - dy * 0.75
        if light > 0.35:
            return C("teal", 5)
        if light > 0.0:
            return C("teal", 4)
        if light > -0.35:
            return C("teal", 3)
        return C("teal", 2 if dx < 0.5 else 1)

    cv.draw_masked(rim_mask, rim_fill, C("teal", 0), 3, 10, 44, 28)

    # Taut cream drumskin stretched across the wide oval mouth
    def skin_mask(x: int, y: int) -> bool:
        return ((x - cx) / rx_skin) ** 2 + ((y - cy) / ry_skin) ** 2 <= 1.0

    def skin_fill(x: int, y: int):
        dx = (x - cx) / rx_skin
        dy = (y - cy) / ry_skin
        r2 = dx * dx + dy * dy
        # Subtle recessed rim shadow under upper-left rolled edge
        if r2 > 0.76 and dy < -0.25:
            return C("cream", 2)
        if r2 > 0.80 and (dx > 0.35 or dy > 0.35):
            return C("cream", 2)

        # Center bass-drum mallet strike ring for instant drumhead read
        center_d2 = ((x - cx) / 3.4) ** 2 + ((y - cy) / 2.1) ** 2
        if 0.45 <= center_d2 <= 1.05:
            return C("cream", 3)

        # Broad top-left taut parchment sheen
        light = -dx * 0.5 - dy * 0.7
        if light > 0.32:
            return C("cream", 6)
        if light > -0.05:
            return C("cream", 5)
        if light > -0.42:
            return C("cream", 4)
        return C("cream", 3)

    cv.draw_masked(skin_mask, skin_fill, C("cream", 0), 5, 11, 42, 27)

    # Drumskin tension clamps / brass rim hooks holding the cream skin taut over the tub lip
    lug_angles = [0.05, 0.75, 1.57, 2.38, 3.09, 3.72, 5.70]
    for ang in lug_angles:
        lx = int(round(cx + (rx_skin + 0.9) * math.cos(ang)))
        ly = int(round(cy + (ry_skin + 0.8) * math.sin(ang)))
        cv.px(lx, ly, C("yellow", 4 if math.cos(ang) < 0.3 else 3))
        cv.px(lx + 1, ly, C("yellow", 0))
        cv.px(lx, ly + 1, C("yellow", 2))

    # 5. Two Brass Claw Feet curling over the upper edge of the sideways bathtub
    def draw_brass_claw_foot(fcx: int, is_left: bool) -> None:
        # Contact shadow on copper tub & upper drumskin rim beneath claw
        for sx in range(fcx - 3, fcx + 4):
            cv.px(sx, 12, C("teal", 0))
            cv.px(sx, 13, C("cream", 1))

        # Sculpted curved brass leg rising from rear tub flank (y=2..9) and curling over rim (y=9..12)
        def leg_mask(x: int, y: int) -> bool:
            if 2 <= y <= 9:
                # Slightly arched ankle stem
                stem_cx = fcx + (-0.5 if is_left else 0.5) * ((9 - y) / 7.0)
                half_w = 2.2 if 3 <= y <= 6 else 1.8
                return abs(x - stem_cx) <= half_w
            return False

        def leg_fill(x: int, y: int):
            if x <= fcx - 1 and y <= 6:
                return C("yellow", 5)
            if x <= fcx:
                return C("yellow", 4)
            return C("yellow", 3 if y <= 6 else 2)

        cv.draw_masked(leg_mask, leg_fill, C("yellow", 0), fcx - 4, 2, fcx + 4, 10)

        # Ball-and-3-talon brass claw gripping right over the upper rolled edge (y=8..12)
        # Outline backing for 3 splayed talons
        for tx in (fcx - 2, fcx, fcx + 2):
            for ty in range(8, 13):
                for ox, oy in ((tx - 1, ty), (tx + 1, ty), (tx, ty + 1), (tx, ty - 1)):
                    if ty <= 11 or oy <= 12:
                        cv.px(ox, oy, C("yellow", 0))
        # clutched brass ball under knuckle
        cv.px(fcx - 1, 10, C("yellow", 2))
        cv.px(fcx + 1, 10, C("yellow", 2))
        # Gleaming knuckle & 3 curved talons
        cv.hline(fcx - 1, fcx + 1, 8, C("yellow", 5))
        cv.hline(fcx - 2, fcx + 2, 9, C("yellow", 4))
        cv.px(fcx - 1, 9, C("yellow", 5))
        # Left talon
        cv.px(fcx - 2, 10, C("yellow", 4))
        cv.px(fcx - 2, 11, C("yellow", 5))
        # Center talon (reaches lowest over edge)
        cv.px(fcx, 10, C("yellow", 4))
        cv.px(fcx, 11, C("yellow", 3))
        cv.px(fcx, 12, C("yellow", 5))
        cv.px(fcx, 13, C("yellow", 0))
        # Right talon
        cv.px(fcx + 2, 10, C("yellow", 3))
        cv.px(fcx + 2, 11, C("yellow", 4))

    draw_brass_claw_foot(14, True)
    draw_brass_claw_foot(33, False)

    return cv.img


def build_parrot_ladder_chair() -> Image.Image:
    cv = PixelCanvas(32, 48)

    # 1. Soft opaque contact shadows under rear legs & two projecting front feet
    cv.fill_ellipse(15.5, 41.0, 9.5, 1.8, C("asphalt", 1))
    cv.fill_ellipse(15.5, 41.0, 7.0, 1.0, C("asphalt", 0))
    cv.fill_ellipse(8.0, 44.8, 5.2, 1.9, C("asphalt", 1))
    cv.fill_ellipse(8.0, 44.8, 3.6, 1.1, C("asphalt", 0))
    cv.fill_ellipse(23.0, 44.8, 5.2, 1.9, C("asphalt", 1))
    cv.fill_ellipse(23.0, 44.8, 3.6, 1.1, C("asphalt", 0))

    # 2. Rear teak support legs & horizontal stretcher bar (shaded deeper under seat)
    for lx0 in (8, 20):
        cv.rect(lx0, 29, lx0 + 3, 40, fill=C("cha", 2), outline=C("cha", 0))
        cv.vline(lx0 + 1, 30, 39, C("cha", 3))
        cv.vline(lx0 + 2, 30, 39, C("cha", 1))
    # Cross stretcher connecting legs
    cv.hline(10, 21, 35, C("cha", 0))
    cv.hline(10, 21, 36, C("cha", 4))
    cv.hline(10, 21, 37, C("cha", 2))
    cv.hline(10, 21, 38, C("cha", 0))

    # 3. Front stout legs & two stout feet projecting forward
    def draw_front_leg_and_stout_foot(leg_x0: int, foot_x0: int, is_left: bool) -> None:
        # Vertical front leg descending from under round teak seat (y=29..38)
        cv.rect(leg_x0, 29, leg_x0 + 5, 38, fill=C("cha", 4), outline=C("cha", 0))
        for y in range(30, 38):
            under_seat = y <= 31
            cv.px(leg_x0 + 1, y, C("cha", 3 if under_seat else 5))
            cv.px(leg_x0 + 2, y, C("cha", 2 if under_seat else 4))
            cv.px(leg_x0 + 3, y, C("cha", 2 if under_seat else (4 if is_left else 3)))
            cv.px(leg_x0 + 4, y, C("cha", 1 if under_seat else 2))

        # Stout foot projecting forward in 3/4 view (foot_x0..foot_x0+8, y=37..45)
        def foot_mask(x: int, y: int) -> bool:
            if not (foot_x0 <= x <= foot_x0 + 8 and 37 <= y <= 45):
                return False
            # Tapers slightly at back (y=37..38) where it joins the leg, flares wide forward (y=39..44)
            if y == 37 and not (leg_x0 <= x <= leg_x0 + 5):
                return False
            if y == 38 and (x == foot_x0 or x == foot_x0 + 8):
                return False
            if y == 45 and (x <= foot_x0 + 1 or x >= foot_x0 + 7):
                return False
            if y == 44 and (x == foot_x0 or x == foot_x0 + 8):
                return False
            return True

        def foot_fill(x: int, y: int):
            rx = x - foot_x0
            if y <= 40:
                # 3/4 Top plane of projecting stout foot
                if rx <= 3 and y in (38, 39):
                    return C("cha", 7 if is_left else 6)
                return C("cha", 6 if rx <= 4 else 5)
            if y == 41:
                # Front bevel ridge between top plane and chunky front toe face
                return C("cha", 6 if rx <= 3 else (5 if rx <= 5 else 4))
            # Chunky vertical front toe face (y=42..44)
            if rx <= 3:
                return C("cha", 4)
            if rx <= 5:
                return C("cha", 3)
            return C("cha", 2 if is_left else 1)

        cv.draw_masked(foot_mask, foot_fill, C("cha", 0), foot_x0, 37, foot_x0 + 8, 45)
        # Smooth join between leg front and projecting foot ramp
        for x in range(leg_x0 + 1, leg_x0 + 5):
            cv.px(x, 37, C("cha", 5 if x <= leg_x0 + 2 else 4))

    draw_front_leg_and_stout_foot(6, 4, True)
    draw_front_leg_and_stout_foot(20, 19, False)

    # 4. Round Teak Seat Halfway Down (y=20..31, centered at cx=15.5)
    # 3/4 elliptical top plane at cy=24.0 (rx=11.5, ry=4.2) + 3px thick front apron down to cy=27.0
    scx = 15.5

    def seat_mask(x: int, y: int) -> bool:
        in_top = ((x - scx) / 11.6) ** 2 + ((y - 24.0) / 4.2) ** 2 <= 1.0
        in_bot = ((x - scx) / 11.6) ** 2 + ((y - 27.0) / 4.2) ** 2 <= 1.0
        if in_top or in_bot:
            return True
        if 24 <= y <= 27 and abs(x - scx) <= 11.6:
            return True
        return False

    def seat_fill(x: int, y: int):
        in_top_interior = ((x - scx) / 10.6) ** 2 + ((y - 23.8) / 3.3) ** 2 <= 1.0
        dx = (x - scx) / 11.5
        if in_top_interior:
            # Rich warm teak grain on 3/4 top plane
            if y in (22, 25) and ((x + y) % 5 in (0, 1)):
                return C("cha", 4 if dx > 0.1 else 5)
            if dx + (y - 24.0) * 0.12 < -0.25:
                return C("cha", 6)
            return C("cha", 5 if dx < 0.35 else 4)

        # Separating front rim bevel highlight along front of top ellipse
        top_edge_y = 23.8 + 3.3 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - scx) / 10.6) ** 2)))
        if abs(y - top_edge_y) <= 0.65 and y >= 24:
            return C("cha", 7 if dx < -0.1 else (6 if dx < 0.35 else 5))

        # Thick curved vertical front edge of the round teak seat
        if dx < -0.45:
            return C("cha", 5)
        if dx < 0.0:
            return C("cha", 4)
        if dx < 0.42:
            return C("cha", 3)
        return C("cha", 2 if dx < 0.72 else 1)

    cv.draw_masked(seat_mask, seat_fill, C("cha", 0), 3, 19, 28, 32)
    # Contact shadow around mortise joints where ladder back meets teak seat
    cv.hline(7, 12, 22, C("cha", 3))
    cv.hline(19, 24, 22, C("cha", 2))

    # 5. Short Blue Ladder Back (two blue stiles + two horizontal blue ladder slats, y=7..22)
    # Horizontal ladder rungs first so uprights frame them cleanly
    for ry0 in (11, 16):
        cv.hline(11, 20, ry0, C("blue", 0))
        for x in range(11, 21):
            # 3/4 top edge of ladder slat
            cv.px(x, ry0 + 1, C("blue", 5 if x <= 15 else 4))
            # Front face of ladder slat
            cv.px(x, ry0 + 2, C("blue", 3 if x <= 16 else 2))
        cv.hline(11, 20, ry0 + 3, C("blue", 0))

    # Left & right painted blue upright stiles (x=7..11 and x=20..24, y=7..22)
    for sx0, is_left in ((7, True), (20, False)):
        cv.rect(sx0, 7, sx0 + 4, 22, fill=C("blue", 3), outline=C("blue", 0))
        for y in range(8, 22):
            cv.px(sx0 + 1, y, C("blue", 5 if y <= 10 else 4))
            cv.px(sx0 + 2, y, C("blue", 3))
            cv.px(sx0 + 3, y, C("blue", 2 if is_left else 1))

    # 6. Red Rope Perch crowning the short blue ladder back (x=4..27, y=2..10)
    # Arching braided red rope bar across top (x=7..24, y=2..8)
    def perch_bar_mask(x: int, y: int) -> bool:
        if not (7 <= x <= 24 and 2 <= y <= 8):
            return False
        u = (x - 15.5) / 8.5
        arch_cy = 4.2 + 1.6 * (u * u)
        return abs(y - arch_cy) <= 2.1

    def perch_bar_fill(x: int, y: int):
        u = (x - 15.5) / 8.5
        arch_cy = 4.2 + 1.6 * (u * u)
        dy = y - arch_cy
        twist = (x + y) % 3
        if dy <= -0.4:
            # 3/4 top plane of braided red rope perch
            return C("red", 5 if twist == 0 else (4 if twist == 1 else 3))
        if dy <= 0.7:
            return C("red", 4 if twist == 1 else (3 if twist == 0 else 2))
        return C("red", 2 if twist == 0 else 1)

    cv.draw_masked(perch_bar_mask, perch_bar_fill, C("red", 0), 6, 1, 25, 9)

    # Plump coiled red rope bindings lashed around top finials of the blue ladder uprights
    def draw_rope_knot(kx0: int, is_left: bool) -> None:
        def knot_mask(x: int, y: int) -> bool:
            if not (kx0 <= x <= kx0 + 6 and 5 <= y <= 10):
                return False
            if (x in (kx0, kx0 + 6)) and (y in (5, 10)):
                return False
            return True

        def knot_fill(x: int, y: int):
            rx = x - kx0
            coil = (y + (rx // 2)) % 2
            if y == 6:
                return C("red", 5 if (rx <= 3 and coil == 0) else 4)
            if y in (7, 8):
                if rx <= 2:
                    return C("red", 4 if coil == 0 else 3)
                return C("red", 3 if coil == 0 else 2)
            return C("red", 2 if rx <= 2 else 1)

        cv.draw_masked(knot_mask, knot_fill, C("red", 0), kx0, 5, kx0 + 6, 10)
        # Small knotted rope end tassel on outer side
        tx = kx0 - 1 if is_left else kx0 + 7
        cv.px(tx, 7, C("red", 0))
        cv.px(tx, 8, C("red", 4 if is_left else 3))
        cv.px(tx, 9, C("red", 0))

    draw_rope_knot(6, True)
    draw_rope_knot(19, False)

    return cv.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGBS:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-hammock-fruit-bin", (48, 32), build_hammock_fruit_bin()),
        ("fa-salvaged-bathtub-bass-drum", (48, 32), build_salvaged_bathtub_bass_drum()),
        ("fa-parrot-ladder-chair", (32, 48), build_parrot_ladder_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()