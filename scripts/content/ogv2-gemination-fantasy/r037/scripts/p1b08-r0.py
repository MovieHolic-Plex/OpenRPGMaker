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
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2e2"[0:4] + "f2"],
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
PALETTE["coolwhite"] = ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"]


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


VALID_RGBS = {hex_to_rgb(hx) for shades in PALETTE.values() for hx in shades}


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), col)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=col)

    def poly(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=col)

    def line(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        self.draw.line([x1, y1, x2, y2], fill=col)


def is_border_pixel(pt: tuple[int, int], mask: set[tuple[int, int]]) -> bool:
    x, y = pt
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_aubergine_sled() -> Image.Image:
    cv = Canvas(32, 16)

    # Soft opaque contact shadow beneath runners and overhanging curved tips
    cv.hline(4, 28, 14, c("pavement", 0))
    cv.hline(6, 26, 14, c("asphalt", 0))
    for tip_x in (12, 13, 14, 18, 19, 20, 24, 25, 26):
        cv.px(tip_x, 15, c("pavement", 0))
    for core_x in (13, 19, 25):
        cv.px(core_x, 15, c("asphalt", 0))

    # Back runner (upper side of horizontal 3/4 sled, curving up at right front)
    cv.hline(3, 26, 3, c("darkwood", 0))
    cv.hline(3, 26, 4, c("wood", 2))
    cv.px(2, 4, c("darkwood", 0))
    cv.px(27, 3, c("wood", 3))
    cv.px(27, 4, c("darkwood", 0))
    cv.px(28, 2, c("wood", 4))
    cv.px(28, 3, c("darkwood", 0))
    cv.px(29, 2, c("darkwood", 0))
    cv.px(28, 1, c("darkwood", 0))

    # Cross-benches connecting back runner to front runner
    for bx in (5, 15, 24):
        cv.rect(bx, 5, bx + 1, 12, c("wood", 2))
        cv.vline(bx - 1, 5, 12, c("darkwood", 0))
        cv.vline(bx + 2, 5, 12, c("darkwood", 0))

    # Slatted wooden deck (3 distinct lengthwise slats with 1px dark gaps)
    slat_rows = [(5, 6), (8, 9), (11, 11)]
    for y_top, y_bot in slat_rows:
        cv.px(1, y_top, c("wood", 0))
        cv.px(27, y_top, c("wood", 0))
        for x in range(2, 27):
            top_shade = c("wood", 6) if x < 9 else (c("wood", 5) if x < 21 else c("wood", 4))
            cv.px(x, y_top, top_shade)
            if (x + y_top) % 7 == 0:
                cv.px(x, y_top, c("wood", 3))
        if y_bot > y_top:
            cv.px(1, y_bot, c("wood", 0))
            cv.px(27, y_bot, c("wood", 0))
            for x in range(2, 27):
                bot_shade = c("wood", 4) if x < 12 else c("wood", 3)
                cv.px(x, y_bot, bot_shade)

    # Dark slat gaps over cross-benches and deck framing
    for gy in (7, 10):
        cv.px(2, gy, c("darkwood", 0))
        cv.px(26, gy, c("darkwood", 0))
        for x in range(3, 26):
            if x in (4, 5, 6, 7, 14, 15, 16, 17, 23, 24, 25):
                cv.px(x, gy, c("darkwood", 0))
            else:
                cv.px(x, gy, c("asphalt", 0))

    # Front runner (lower side of sled showing 3/4 vertical face & iron blade)
    cv.px(2, 12, c("wood", 0))
    cv.px(2, 13, c("steel", 0))
    for x in range(3, 28):
        w_col = c("wood", 4) if x < 10 else (c("wood", 3) if x < 22 else c("wood", 2))
        s_col = c("steel", 3) if x < 11 else (c("steel", 2) if x < 22 else c("steel", 1))
        cv.px(x, 12, w_col)
        cv.px(x, 13, s_col)
    for post_x in (5, 15, 24):
        cv.px(post_x, 12, c("wood", 1))

    # Upturned sled runner curl at right front + nose tie-bar joining both runners
    runner_curl = [
        (27, 12, c("wood", 3)),
        (28, 11, c("wood", 4)),
        (28, 12, c("steel", 2)),
        (29, 10, c("wood", 4)),
        (29, 11, c("steel", 1)),
        (30, 8, c("wood", 5)),
        (30, 9, c("wood", 3)),
        (30, 10, c("steel", 0)),
        (29, 9, c("wood", 0)),
        (30, 7, c("wood", 0)),
    ]
    for rx, ry, rcol in runner_curl:
        cv.px(rx, ry, rcol)
    # Nose crossbar linking back runner curl (28,2) to front runner curl (30,8)
    cv.line(28, 3, 29, 7, c("wood", 4))
    cv.line(29, 3, 30, 7, c("wood", 0))

    # Three plump purple aubergines lying diagonally across the sled:
    # Green caps sit over the back runner (y=2..5); curved tips extend past front runner (y=12..14).
    for idx in range(3):
        x0 = 7.0 + idx * 6.0
        samples = []
        steps = 48
        for s in range(steps + 1):
            t = s / steps
            # Diagonal spine with gentle upward/right hook at the lower tip
            hook = max(0.0, (t - 0.72) / 0.28)
            cx = x0 + 5.2 * t + 1.3 * (hook ** 1.6)
            cy = 3.0 + 10.7 * t + 0.4 * math.sin(t * math.pi) - 0.35 * (hook ** 2)
            # Plump eggplant profile: slender neck -> swollen belly -> tapered curved tip
            if t < 0.52:
                u = t / 0.52
                rad = 1.45 + 1.45 * math.sin(u * math.pi * 0.5)
            else:
                u = (t - 0.52) / 0.48
                rad = 2.90 * ((1.0 - u) ** 0.72) + 0.98 * u
            samples.append((t, cx, cy, rad))

        mask: set[tuple[int, int]] = set()
        closest_info: dict[tuple[int, int], tuple[float, float, float, float]] = {}
        for y in range(1, 16):
            for x in range(3, 29):
                best_norm = 999.0
                best_data = (0.0, 0.0, 0.0, 1.0)
                for t, cx, cy, rad in samples:
                    dx = (x + 0.5) - cx
                    dy = (y + 0.5) - cy
                    dist = math.hypot(dx, dy)
                    norm = dist / rad
                    if norm < best_norm:
                        best_norm = norm
                        best_data = (t, dx, dy, rad)
                if best_norm <= 1.0:
                    mask.add((x, y))
                    closest_info[(x, y)] = best_data

        # Cast 1px contact shadow onto the sled slats & front runner just right/below each aubergine
        for (mx, my) in mask:
            sx, sy = mx + 1, my + 1
            if (sx, sy) not in mask and 5 <= sy <= 13 and 3 <= sx <= 27:
                cur = cv.get(sx, sy)
                if cur[3] == 255 and sy == 12:
                    cv.px(sx, sy, c("wood", 0))
                elif cur[3] == 255 and sy == 13:
                    cv.px(sx, sy, c("steel", 0))
                elif cur[3] == 255 and sy in (5, 6, 8, 9, 11):
                    cv.px(sx, sy, c("wood", 1))

        # Fill shaded aubergine body with material outline ink[0]
        for pt in mask:
            px_x, px_y = pt
            if is_border_pixel(pt, mask):
                cv.px(px_x, px_y, c("ink", 0))
                continue
            t, dx, dy, rad = closest_info[pt]
            # Axis perpendicular to diagonal (1, 1.8) -> upper-left is negative, lower-right is positive
            light_proj = (dx * 0.65 + dy * 0.45) / max(rad, 0.8)
            belly_boost = -0.15 if 0.25 < t < 0.72 else 0.10
            v = light_proj + belly_boost
            if v < -0.42:
                col = c("pink", 3)
            elif v < -0.15:
                col = c("pink", 2)
            elif v < 0.16:
                col = c("pink", 1)
            elif v < 0.40:
                col = c("rooftile", 1)
            elif v < 0.62:
                col = c("pink", 0)
            else:
                col = c("ink", 1)
            cv.px(px_x, px_y, col)

        # Crisp glossy highlight streak along upper-left swell
        gx = int(round(x0 + 1.2))
        cv.px(gx, 6, c("pink", 4))
        cv.px(gx + 1, 7, c("pink", 4))
        cv.px(gx + 1, 8, c("pink", 3))
        cv.px(gx + 2, 9, c("pink", 2))

        # Green spiky calyx cap & stem positioned squarely over the back runner (y=1..5)
        ix = int(round(x0))
        cap_pixels = [
            # Curved stem poking up-left
            (ix - 2, 1, c("foliage", 0)),
            (ix - 1, 1, c("foliage", 5)),
            (ix, 1, c("foliage", 0)),
            (ix - 2, 2, c("foliage", 0)),
            (ix - 1, 2, c("foliage", 4)),
            # Upper cap crown
            (ix, 2, c("foliage", 5)),
            (ix + 1, 2, c("foliage", 3)),
            (ix + 2, 2, c("foliage", 0)),
            (ix - 2, 3, c("foliage", 0)),
            (ix - 1, 3, c("foliage", 5)),
            (ix, 3, c("foliage", 4)),
            (ix + 1, 3, c("foliage", 3)),
            (ix + 2, 3, c("foliage", 1)),
            (ix + 3, 3, c("foliage", 0)),
            # Pointed sepal fingers gripping purple shoulder over runner
            (ix - 1, 4, c("foliage", 4)),
            (ix, 4, c("foliage", 3)),
            (ix + 1, 4, c("foliage", 2)),
            (ix + 2, 4, c("foliage", 3)),
            (ix - 2, 4, c("foliage", 0)),
            (ix + 3, 4, c("foliage", 0)),
            (ix - 1, 5, c("foliage", 3)),
            (ix + 1, 5, c("foliage", 4)),
            (ix, 5, c("foliage", 0)),
            (ix + 2, 5, c("foliage", 0)),
        ]
        for cx_p, cy_p, c_col in cap_pixels:
            cv.px(cx_p, cy_p, c_col)

    return cv.img


def draw_cauliflower_cart() -> Image.Image:
    cv = Canvas(48, 32)

    # Ground contact shadow under rear legs, barrow belly, and front single wheel
    cv.hline(11, 20, 29, c("pavement", 0))
    cv.hline(12, 18, 29, c("asphalt", 0))
    cv.hline(12, 17, 30, c("pavement", 0))
    cv.hline(21, 33, 29, c("pavement", 0))
    cv.hline(34, 45, 29, c("pavement", 0))
    cv.hline(36, 43, 29, c("asphalt", 0))
    cv.hline(35, 44, 30, c("pavement", 0))
    cv.hline(38, 41, 30, c("asphalt", 0))

    # Back handle (3/4 depth behind front handle)
    cv.rect(4, 13, 11, 14, c("wood", 3))
    cv.hline(4, 11, 12, c("wood", 0))
    cv.hline(4, 10, 15, c("wood", 0))
    cv.vline(3, 13, 14, c("wood", 0))
    cv.hline(5, 10, 13, c("wood", 4))

    # Back wooden support leg
    cv.rect(17, 22, 18, 27, c("wood", 2))
    cv.vline(16, 22, 27, c("wood", 0))
    cv.vline(19, 22, 27, c("wood", 0))
    cv.hline(17, 18, 28, c("wood", 0))

    # Far-side axle fork arm behind the wheel
    cv.line(33, 19, 40, 23, c("wood", 1))
    cv.line(33, 20, 40, 24, c("wood", 0))

    # Single spoked wheel completely clear beneath the sloped front nose of the barrow
    wcx, wcy = 40.0, 24.0
    # Spokes drawn inside open wheel center first
    spoke_lines = [
        (40, 20, 40, 28),
        (36, 24, 44, 24),
        (37, 21, 43, 27),
        (37, 27, 43, 21),
    ]
    for sx1, sy1, sx2, sy2 in spoke_lines:
        cv.line(sx1, sy1, sx2, sy2, c("wood", 3))
    cv.px(39, 21, c("wood", 4))
    cv.px(37, 24, c("wood", 4))
    cv.px(38, 22, c("wood", 4))

    # Felloe wooden rim and outer iron tire
    for y in range(18, 31):
        for x in range(34, 47):
            dist = math.hypot((x + 0.5) - (wcx + 0.5), (y + 0.5) - (wcy + 0.5))
            if 4.35 <= dist <= 5.45:
                # Iron tire outline / rim
                if dist >= 4.95:
                    cv.px(x, y, c("steel", 0))
                else:
                    lit = (x - wcx) + (y - wcy)
                    cv.px(x, y, c("steel", 4) if lit < -2 else (c("steel", 2) if lit < 2 else c("steel", 1)))
            elif 3.25 <= dist < 4.35:
                # Wooden felloe inside iron tire
                lit = (x - wcx) + (y - wcy)
                if dist < 3.55:
                    cv.px(x, y, c("wood", 0))
                else:
                    cv.px(x, y, c("wood", 5) if lit < -2 else (c("wood", 3) if lit < 2 else c("wood", 1)))

    # Near-side wooden chassis sill & axle bracket reaching forward into wheel hub
    cv.line(29, 22, 39, 24, c("wood", 4))
    cv.line(29, 21, 39, 23, c("wood", 0))
    cv.line(29, 23, 39, 25, c("wood", 0))

    # Iron wheel hub & axle bolt
    cv.rect(39, 23, 41, 25, c("steel", 0))
    cv.px(39, 23, c("steel", 4))
    cv.px(40, 24, c("steel", 5))
    cv.px(40, 23, c("steel", 3))
    cv.px(39, 24, c("steel", 3))

    # Front wooden handle and under-tray chassis beam
    cv.rect(2, 18, 11, 19, c("wood", 4))
    cv.hline(2, 10, 18, c("wood", 6))
    cv.hline(2, 11, 17, c("wood", 0))
    cv.hline(2, 11, 20, c("wood", 0))
    cv.vline(1, 18, 19, c("wood", 0))
    cv.rect(11, 22, 30, 23, c("wood", 3))
    cv.hline(11, 30, 23, c("wood", 0))

    # Front wooden support leg and diagonal brace
    cv.rect(13, 22, 14, 28, c("wood", 4))
    cv.vline(14, 23, 28, c("wood", 2))
    cv.vline(12, 22, 28, c("wood", 0))
    cv.vline(15, 22, 28, c("wood", 0))
    cv.hline(13, 14, 29, c("wood", 0))
    cv.line(15, 27, 20, 23, c("wood", 3))
    cv.line(15, 28, 21, 23, c("wood", 0))

    # Green painted wooden barrow tray (midori ramp) in 3/4 top-down perspective
    # Back/top interior plane of barrow
    tray_top = [(12, 11), (39, 11), (35, 15), (9, 15)]
    cv.poly(tray_top, c("midori", 1))
    cv.hline(12, 39, 10, c("midori", 0))
    cv.line(9, 15, 12, 11, c("midori", 0))

    # Sloped right-front headboard plane (angled cleanly above the front wheel)
    nose_poly = [(35, 15), (39, 11), (34, 18), (30, 22)]
    for y in range(11, 23):
        for x in range(30, 40):
            # Inside parallelogram between top edge (35,15)-(39,11) and bottom edge (30,22)-(34,18)
            # Parameterize along slope dx_top = x - y structure
            pass
    cv.poly(nose_poly, c("midori", 2))
    cv.line(37, 13, 32, 20, c("midori", 1))
    cv.line(39, 11, 34, 18, c("midori", 0))
    cv.line(34, 18, 30, 22, c("midori", 0))

    # Front side wall of green wooden barrow (horizontal planks, vertical battens, rim bevel)
    for y in range(15, 23):
        x_left = 9 + (y - 15) // 3
        x_right = 35 - int(round((y - 15) * 5.0 / 7.0))
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or y == 22:
                cv.px(x, y, c("midori", 0))
            elif y == 15:
                cv.px(x, y, c("midori", 5) if x < 28 else c("midori", 4))
            elif y == 19:
                cv.px(x, y, c("midori", 1))
            elif y < 19:
                cv.px(x, y, c("midori", 4) if x < 24 else c("midori", 3))
            else:
                cv.px(x, y, c("midori", 3) if x < 22 else c("midori", 2))

    # Vertical wooden corner/center battens and iron bolts on barrow wall
    for bx in (12, 22, 30):
        y_end = 21 if bx < 30 else 20
        for by in range(16, y_end + 1):
            cv.px(bx, by, c("midori", 4) if bx < 25 else c("midori", 3))
            cv.px(bx + 1, by, c("midori", 1))
        cv.px(bx, 17, c("steel", 4))
        if y_end >= 20:
            cv.px(bx, 20, c("steel", 3))

    # Helper to draw rich ribbed cauliflower wrapper leaves (foliage ramp)
    def draw_leaf(
        pts: list[tuple[float, float]],
        vein: tuple[int, int, int, int],
        cast_shadow_on_barrow: bool = False,
    ) -> None:
        # Rasterize polygon mask
        tmp = Image.new("L", (48, 32), 0)
        ImageDraw.Draw(tmp).polygon([(int(round(px)), int(round(py))) for px, py in pts], fill=255)
        mask = {(x, y) for y in range(32) for x in range(48) if tmp.getpixel((x, y)) > 0}
        if cast_shadow_on_barrow:
            for (lx, ly) in mask:
                if (lx, ly + 1) not in mask and 15 <= ly + 1 <= 21:
                    cur = cv.get(lx, ly + 1)
                    if cur[3] == 255:
                        cv.px(lx, ly + 1, c("midori", 0))
        vx1, vy1, vx2, vy2 = vein
        for pt in mask:
            lx, ly = pt
            if is_border_pixel(pt, mask):
                cv.px(lx, ly, c("foliage", 0))
            else:
                shade_val = (lx - 18) * 0.08 + (ly - 10) * 0.14
                if shade_val < 0.15:
                    cv.px(lx, ly, c("foliage", 5))
                elif shade_val < 0.75:
                    cv.px(lx, ly, c("foliage", 4))
                elif shade_val < 1.35:
                    cv.px(lx, ly, c("foliage", 3))
                else:
                    cv.px(lx, ly, c("foliage", 2))
        cv.line(vx1, vy1, vx2, vy2, c("foliage", 6))

    # Upper-back cradle wrapper leaves framing the oversized cauliflower head
    draw_leaf([(10, 8), (14, 4), (19, 6), (17, 12), (11, 12)], (15, 9, 12, 7))
    draw_leaf([(30, 6), (36, 5), (40, 8), (37, 12), (31, 12)], (33, 10, 37, 7))

    # Spreading side wrapper leaves draping dramatically over left, front, and right sides of barrow
    # Left leaf spreading out over left rim above handles
    draw_leaf([(6, 13), (9, 10), (16, 11), (15, 16), (10, 17), (7, 15)], (14, 12, 8, 14), True)
    # Right-front leaf spreading over the sloped nose above the clear front wheel
    draw_leaf([(32, 11), (38, 9), (42, 12), (41, 15), (36, 15), (32, 14)], (34, 12, 39, 12), True)
    # Front-left leaf draping down over the green wooden planks
    draw_leaf([(12, 13), (21, 13), (22, 17), (18, 20), (14, 19), (12, 16)], (18, 14, 16, 18), True)
    # Front-right broad leaf draping over center-right front planks
    draw_leaf([(21, 13), (32, 12), (33, 16), (29, 20), (24, 19), (21, 16)], (25, 13, 27, 18), True)

    # Oversized cream cauliflower head rising high above the green barrow (x=13..36, y=2..15)
    # Defined as overlapping 3D floret clusters so both silhouette and interior read as bumpy curd
    florets = [
        # Outer/lower ring of florets
        (16.2, 10.5, 3.3),
        (32.5, 10.5, 3.2),
        (15.8, 7.2, 3.1),
        (31.8, 7.2, 3.1),
        (19.5, 4.8, 3.3),
        (28.8, 4.8, 3.3),
        (24.2, 4.0, 3.7),
        # Lower-front florets nestled into wrapper leaves
        (19.0, 12.2, 3.3),
        (29.5, 12.0, 3.3),
        (24.2, 12.6, 3.6),
        # Plump prominent central/upper crown florets
        (20.5, 8.2, 3.8),
        (28.2, 8.5, 3.7),
        (24.5, 7.6, 4.1),
    ]

    cauli_mask: set[tuple[int, int]] = set()
    for y in range(1, 18):
        for x in range(11, 39):
            for fx, fy, fr in florets:
                # Slightly wider horizontally for 3/4 dome feel
                dx = ((x + 0.5) - fx) / 1.08
                dy = (y + 0.5) - fy
                if dx * dx + dy * dy <= fr * fr:
                    cauli_mask.add((x, y))
                    break

    # First pass: global 3/4 dome volume + crisp 1px cream[0] outer contour
    cx_dome, cy_dome = 24.2, 8.5
    for pt in cauli_mask:
        px_x, px_y = pt
        if is_border_pixel(pt, cauli_mask):
            # Bottom border tucked into green leaves gets deep shadow
            cv.px(px_x, px_y, c("cream", 0))
            continue
        gx = (px_x - cx_dome) / 11.5
        gy = (px_y - cy_dome) / 7.0
        g_light = gx * 0.55 + gy * 0.65
        if g_light < -0.35:
            col = c("cream", 6)
        elif g_light < 0.0:
            col = c("cream", 5)
        elif g_light < 0.32:
            col = c("cream", 4)
        elif g_light < 0.60:
            col = c("cream", 3)
        else:
            col = c("cream", 2)
        cv.px(px_x, px_y, col)

    # Second pass: sculpt individual floret sub-domes, crevices, and bumpy curd texture
    interior = {pt for pt in cauli_mask if not is_border_pixel(pt, cauli_mask)}
    for fx, fy, fr in florets:
        f_pts = set()
        for (px_x, px_y) in interior:
            dx = ((px_x + 0.5) - fx) / 1.08
            dy = (px_y + 0.5) - fy
            d_norm = math.hypot(dx, dy) / fr
            if d_norm <= 0.96:
                f_pts.add((px_x, px_y))

        for (px_x, px_y) in f_pts:
            dx = ((px_x + 0.5) - fx) / (fr * 1.08)
            dy = ((px_y + 0.5) - fy) / fr
            d_norm = math.hypot(dx, dy)
            gx = (px_x - cx_dome) / 11.5
            gy = (px_y - cy_dome) / 7.0
            global_bias = gx * 0.42 + gy * 0.52
            local_light = dx * 0.50 + dy * 0.55

            # Soft floret crevice edge around each sub-cluster
            if d_norm > 0.78 and (dx > 0.15 or dy > 0.20):
                shade_idx = 1 if global_bias > 0.25 else (2 if global_bias > -0.15 else 3)
                cv.px(px_x, px_y, c("cream", shade_idx))
            else:
                combined = global_bias * 0.6 + local_light * 0.55
                # Fine curd dimple stipple for unmistakable cauliflower texture at 1x
                dimple = 0.14 if ((px_x * 3 + px_y * 5) % 4 == 0) else 0.0
                v = combined + dimple
                if v < -0.30:
                    idx = 6
                elif v < -0.04:
                    idx = 5
                elif v < 0.22:
                    idx = 4
                elif v < 0.48:
                    idx = 3
                elif v < 0.72:
                    idx = 2
                else:
                    idx = 1
                cv.px(px_x, px_y, c("cream", idx))

    # Extra crisp Y-crevices between major florets so curd divisions pop at 1x
    crevice_pixels = [
        (20, 6, 3), (21, 7, 2), (21, 8, 2),
        (27, 6, 2), (27, 7, 2), (26, 9, 2),
        (18, 9, 2), (19, 10, 2), (22, 10, 2), (23, 11, 1),
        (28, 10, 1), (29, 11, 1), (31, 9, 1),
        (17, 5, 4), (24, 5, 3), (25, 11, 2),
    ]
    for cx_p, cy_p, c_idx in crevice_pixels:
        if (cx_p, cy_p) in interior:
            cv.px(cx_p, cy_p, c("cream", c_idx))

    # Small inner leaf tips tucking up around the base of the cauliflower curd
    tuck_leaves = [
        [(13, 13), (15, 11), (17, 14)],
        [(21, 14), (23, 12), (25, 14)],
        [(30, 14), (33, 11), (35, 13)],
    ]
    for tri in tuck_leaves:
        cv.poly(tri, c("foliage", 3))
        cv.px(tri[1][0], tri[1][1], c("foliage", 0))
        cv.px(tri[1][0], tri[1][1] + 1, c("foliage", 5))

    return cv.img


def draw_pumpkin_seed_loaf() -> Image.Image:
    cv = Canvas(32, 16)

    # Soft opaque contact shadow beneath low round board and pulled-forward petal
    cv.hline(4, 27, 14, c("pavement", 0))
    cv.hline(7, 25, 14, c("asphalt", 0))
    cv.hline(9, 24, 15, c("pavement", 0))
    cv.hline(19, 23, 15, c("asphalt", 0))

    # Low round wooden board in 3/4 top-down perspective (ellipse + front vertical rim)
    bcx, bcy_top, bcy_bot = 15.0, 9.0, 10.4
    brx, bry = 13.2, 4.3
    board_top: set[tuple[int, int]] = set()
    board_all: set[tuple[int, int]] = set()
    for y in range(4, 15):
        for x in range(1, 30):
            dx = ((x + 0.5) - bcx) / brx
            dy_t = ((y + 0.5) - bcy_top) / bry
            dy_b = ((y + 0.5) - bcy_bot) / bry
            in_top = (dx * dx + dy_t * dy_t) <= 1.0
            in_bot = (dx * dx + dy_b * dy_b) <= 1.0
            in_mid = abs(dx) <= 1.0 and (bcy_top <= (y + 0.5) <= bcy_bot)
            if in_top:
                board_top.add((x, y))
            if in_top or in_bot or in_mid:
                board_all.add((x, y))

    for pt in board_all:
        bx, by = pt
        if is_border_pixel(pt, board_all):
            cv.px(bx, by, c("wood", 0))
        elif pt in board_top:
            # Top plane of wooden board with subtle horizontal wood grain
            light = (bx - 15.0) * 0.05 + (by - 9.0) * 0.10
            grain = -0.15 if (by % 2 == 0 and (bx + by) % 5 != 0) else 0.08
            v = light + grain
            if v < -0.22:
                cv.px(bx, by, c("wood", 6))
            elif v < 0.08:
                cv.px(bx, by, c("wood", 5))
            elif v < 0.35:
                cv.px(bx, by, c("wood", 4))
            else:
                cv.px(bx, by, c("wood", 3))
        else:
            # Front vertical edge of low round board
            if bx < 11:
                cv.px(bx, by, c("wood", 3))
            elif bx < 20:
                cv.px(bx, by, c("wood", 2))
            else:
                cv.px(bx, by, c("wood", 1))

    # Helper to draw a chunky 3D golden petal bun in 3/4 view (top crown + baked front depth)
    def draw_petal_bun(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        depth: float,
        torn_back_left: bool = False,
        cast_board_shadow: bool = True,
    ) -> set[tuple[int, int]]:
        bun_top: set[tuple[int, int]] = set()
        bun_all: set[tuple[int, int]] = set()
        for y in range(0, 16):
            for x in range(1, 30):
                dx = ((x + 0.5) - cx) / rx
                dy_t = ((y + 0.5) - cy) / ry
                dy_b = ((y + 0.5) - (cy + depth)) / ry
                in_t = (dx * dx + dy_t * dy_t) <= 1.0
                in_b = (dx * dx + dy_b * dy_b) <= 1.0
                in_m = abs(dx) <= 1.0 and (cy <= (y + 0.5) <= cy + depth)
                if in_t:
                    bun_top.add((x, y))
                if in_t or in_b or in_m:
                    bun_all.add((x, y))

        if cast_board_shadow:
            for (px_x, px_y) in bun_all:
                sx, sy = px_x + 1, px_y + 1
                if (sx, sy) not in bun_all and (sx, sy) in board_all and not is_border_pixel((sx, sy), board_all):
                    cv.px(sx, sy, c("wood", 1))

        for pt in bun_all:
            px_x, px_y = pt
            dx = ((px_x + 0.5) - cx) / rx
            dy = ((px_y + 0.5) - (cy + depth * 0.45)) / (ry + depth * 0.5)

            # Soft pale torn bread crumb on inner back-left face of the pulled-forward petal
            if torn_back_left and dx < 0.05 and dy < -0.05:
                if is_border_pixel(pt, bun_all):
                    cv.px(px_x, px_y, c("orange", 2) if dx < -0.55 else c("cream", 2))
                else:
                    crumb_idx = 6 if (dx + dy) < -0.75 else (5 if (dx + dy) < -0.35 else 4)
                    cv.px(px_x, px_y, c("cream", crumb_idx))
                continue

            if is_border_pixel(pt, bun_all):
                cv.px(px_x, px_y, c("orange", 0))
                continue

            # Combine local 3D bun normal with global top-left sunlight across loaf
            global_l = (px_x - 14.0) * 0.025 + (px_y - 6.0) * 0.04
            local_l = dx * 0.45 + dy * 0.62
            v = local_l + global_l
            if pt in bun_top and v < -0.45:
                col = c("yellow", 5)
            elif pt in bun_top and v < -0.12:
                col = c("orange", 5)
            elif v < 0.22:
                col = c("orange", 4)
            elif v < 0.52:
                col = c("orange", 3)
            elif v < 0.78:
                col = c("orange", 2)
            else:
                col = c("orange", 1)
            cv.px(px_x, px_y, col)

        return bun_all

    # Painter's order (back to front) for broad sunflower loaf petals:
    # 1. Back row of chunky golden petal buns
    draw_petal_bun(14.5, 2.5, 2.7, 1.6, 0.9)
    draw_petal_bun(10.0, 3.0, 2.7, 1.7, 1.0)
    draw_petal_bun(19.0, 3.0, 2.7, 1.7, 1.0)

    # 2. Left and right mid-side petal buns
    draw_petal_bun(6.8, 5.4, 2.9, 1.9, 1.2)
    draw_petal_bun(22.4, 5.4, 2.9, 1.9, 1.2)

    # 3. Dark seeded center disc nestled inside the petal ring (x=10..19, y=4..8)
    scx, scy, srx, sry = 14.6, 5.9, 4.9, 2.35
    seed_mask: set[tuple[int, int]] = set()
    for y in range(3, 10):
        for x in range(9, 21):
            dx = ((x + 0.5) - scx) / srx
            dy = ((y + 0.5) - scy) / sry
            if dx * dx + dy * dy <= 1.0:
                seed_mask.add((x, y))

    for pt in seed_mask:
        sx, sy = pt
        if is_border_pixel(pt, seed_mask):
            cv.px(sx, sy, c("wood", 0))
        else:
            base = c("soil", 1) if (sx + sy) % 2 == 0 else c("wood", 1)
            cv.px(sx, sy, base)

    # Dense green & toasted pumpkin seeds (pepitas) across the dark center
    pepitas = [
        (11, 5, c("moss", 4)),
        (12, 5, c("cream", 4)),
        (13, 4, c("moss", 3)),
        (14, 5, c("straw", 4)),
        (15, 4, c("moss", 4)),
        (16, 5, c("cream", 4)),
        (17, 5, c("moss", 2)),
        (18, 6, c("moss", 4)),
        (11, 6, c("moss", 2)),
        (12, 6, c("moss", 4)),
        (13, 6, c("wood", 0)),
        (14, 6, c("moss", 3)),
        (15, 6, c("cream", 4)),
        (16, 6, c("moss", 4)),
        (17, 6, c("straw", 4)),
        (12, 7, c("straw", 4)),
        (13, 7, c("moss", 4)),
        (15, 7, c("moss", 2)),
        (16, 7, c("moss", 3)),
    ]
    for px_x, px_y, pcol in pepitas:
        if (px_x, px_y) in seed_mask:
            cv.px(px_x, px_y, pcol)

    # Exposed pale torn crumb pocket on the front-right of center where one petal was pulled forward
    cv.px(17, 7, c("cream", 4))
    cv.px(18, 7, c("cream", 5))
    cv.px(18, 8, c("wood", 1))
    cv.px(17, 8, c("wood", 2))

    # 4. Front-left and front-center chunky attached petal buns
    draw_petal_bun(8.1, 8.3, 3.0, 2.0, 1.5)
    draw_petal_bun(13.3, 9.0, 3.0, 2.0, 1.6)

    # Keep a deliberate 2px board gap at x=17..18, y=8..10 before the pulled-forward petal
    cv.px(17, 9, c("wood", 2))
    cv.px(18, 9, c("wood", 1))
    cv.px(17, 10, c("wood", 2))

    # 5. One petal pulled forward (front-right, detached onto/over the front-right board rim)
    pulled_mask = draw_petal_bun(21.2, 10.3, 3.2, 2.0, 1.7, torn_back_left=True, cast_board_shadow=True)

    # Subtle stray pepita seeds on a couple of golden buns & pulled petal for cohesion
    if (21, 10) in pulled_mask:
        cv.px(21, 10, c("moss", 4))
    if (22, 10) in pulled_mask:
        cv.px(22, 10, c("cream", 4))
    cv.px(13, 9, c("straw", 4))
    cv.px(8, 8, c("moss", 4))

    return cv.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main() -> None:
    random.seed(1634)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-aubergine-sled", (32, 16), draw_aubergine_sled()),
        ("fa-market-cauliflower-cart", (48, 32), draw_cauliflower_cart()),
        ("fa-market-pumpkin-seed-loaf", (32, 16), draw_pumpkin_seed_loaf()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()