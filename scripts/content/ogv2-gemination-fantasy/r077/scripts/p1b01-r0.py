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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class PixelLayer:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.pixels = {}

    def px(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.pixels[(ix, iy)] = color

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.px(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            for x in range(int(x1), int(x2) + 1):
                self.px(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, color)


def composite_layer(img, layer, outline_color=None, skip_outline=None):
    w, h = img.size
    pix = img.load()
    if outline_color is not None:
        for (x, y) in layer.pixels:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in layer.pixels:
                    if skip_outline is not None and (nx, ny) in skip_outline:
                        continue
                    pix[nx, ny] = outline_color
    for (x, y), c in layer.pixels.items():
        pix[x, y] = c


def draw_forked_camp_lounger():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    st = PAL["stone"]
    yl = PAL["yellow"]
    asp = PAL["asphalt"]

    # 1. Soft stepped opaque ground contact shadow
    shadow = PixelLayer(w, h)
    shadow.ellipse(9.0, 27.0, 5.2, 2.1, asp[1])
    shadow.ellipse(9.0, 27.0, 3.8, 1.3, asp[0])
    shadow.rect(12, 26, 36, 29, asp[1])
    shadow.rect(13, 27, 35, 28, asp[0])
    shadow.ellipse(36.5, 27.5, 5.0, 2.2, asp[1])
    shadow.ellipse(36.5, 27.5, 3.6, 1.4, asp[0])
    # Contact shadow under back branch stub foot in the open fork gap
    shadow.rect(35, 14, 39, 15, asp[1])
    shadow.hline(36, 38, 14, asp[0])
    composite_layer(img, shadow, outline_color=None)

    # 2. Back driftwood trunk bolster, upper forked arm & curled pale tip
    back_wood = PixelLayer(w, h)

    # Thick driftwood trunk bolster on the left (x=3..13, y=7..26)
    for x in range(3, 14):
        if x == 3:
            yt, yb = 10, 19
        elif x == 4:
            yt, yb = 8, 21
        elif x <= 7:
            yt, yb = 7, 22
        elif x <= 11:
            yt, yb = 7, 23
        else:
            yt, yb = 7, 22

        for y in range(yt, yb + 1):
            if x <= 5:
                # Weathered cut/gnarled trunk end face
                dist = abs(y - 14.5)
                if dist < 1.6:
                    c = st[1]
                elif dist < 3.4:
                    c = st[3]
                elif y < 12:
                    c = st[4]
                else:
                    c = st[2]
            else:
                # 3/4 top-down rounded driftwood trunk bolster
                rel = (y - yt) / max(1.0, float(yb - yt))
                if rel < 0.20:
                    c = st[6] if x <= 9 else st[5]
                elif rel < 0.44:
                    c = st[5] if (x + y) % 5 != 0 else st[4]
                elif rel < 0.68:
                    c = st[4] if (x * 3 + y) % 7 != 0 else st[3]
                elif rel < 0.86:
                    c = st[3]
                else:
                    c = st[2]
            back_wood.px(x, y, c)

    # Driftwood grain lines & knot on head trunk
    back_wood.hline(6, 11, 10, st[4])
    back_wood.hline(7, 12, 13, st[3])
    back_wood.hline(6, 10, 17, st[2])
    back_wood.px(8, 12, st[2])
    back_wood.px(9, 12, st[5])

    # Stout front-left trunk root foot resting on ground (x=8..11, y=22..26)
    for y in range(22, 27):
        back_wood.px(8, y, st[4] if y < 25 else st[3])
        back_wood.px(9, y, st[3])
        back_wood.px(10, y, st[2])
        back_wood.px(11, y, st[1] if y >= 24 else st[2])

    # Upper/back forked driftwood arm (x=12..37)
    def upper_arm_y(x):
        if x <= 19:
            return 7
        if x <= 33:
            return 8
        return 7

    for x in range(12, 38):
        yb = upper_arm_y(x)
        bleach = x >= 29
        back_wood.px(x, yb, st[6] if (bleach or x % 6 == 0) else st[5])
        back_wood.px(x, yb + 1, st[5] if bleach else st[4])
        back_wood.px(x, yb + 2, st[3] if (bleach and x % 2 == 0) else st[2])

    # Short gnarled support stub under upper arm near foot (x=35..37, y=10..13)
    for y in range(10, 14):
        back_wood.px(35, y, st[3])
        back_wood.px(36, y, st[2])
        back_wood.px(37, y, st[1])

    # Upper pale branch tip curling UP at the foot (x=37..41, y=3..9)
    upper_curl_pts = [
        (37, 7, st[5]), (37, 8, st[4]), (37, 9, st[3]),
        (38, 6, st[6]), (38, 7, st[5]), (38, 8, st[4]), (38, 9, st[3]),
        (39, 5, st[6]), (39, 6, st[5]), (39, 7, st[5]), (39, 8, st[3]),
        (40, 3, st[6]), (40, 4, st[6]), (40, 5, st[5]), (40, 6, st[5]), (40, 7, st[3]),
        (41, 4, st[5]), (41, 5, st[4]), (41, 6, st[3]),
        (39, 3, st[6]), (38, 3, st[6]),
        (37, 3, st[6]), (37, 4, st[5]),
    ]
    for cx, cy, cc in upper_curl_pts:
        back_wood.px(cx, cy, cc)

    composite_layer(img, back_wood, outline_color=st[0])

    # 3. Ochre webbing stretched between the arms (x=12..35, y=7..22)
    webbing = PixelLayer(w, h)
    strap_xs = [14, 18, 22, 26, 30, 34]

    for x in range(13, 36):
        sag = 1 if 20 <= x <= 29 else 0
        y_top = upper_arm_y(x) + 3
        y_bot = 21
        # Concave side margins at head crotch (x=13) and foot edge (x=35)
        for y in range(y_top, y_bot + 1):
            webbing.px(x, y, yl[0])

        # 3 lengthwise ochre straps (H0, H1, H2)
        h_bands = [
            (0, 11 + sag, 12 + sag),
            (1, 14 + sag, 16 + sag),
            (2, 18 + sag, 19 + sag),
        ]
        for h_idx, hy0, hy1 in h_bands:
            for y in range(hy0, hy1 + 1):
                lit_bias = 1 if (x < 23 and h_idx == 0) else 0
                if y == hy0:
                    c = yl[3 + lit_bias]
                elif y == hy1:
                    c = yl[1] if (x > 28 and h_idx == 2) else yl[2]
                else:
                    c = yl[3]
                webbing.px(x, y, c)

    # Head anchor strap lashing around fork crotch (x=12..13, y=10..20)
    for y in range(10, 21):
        webbing.px(12, y, yl[3] if y < 15 else yl[2])
        webbing.px(13, y, yl[2] if y % 3 != 0 else yl[1])

    # 6 cross straps wrapping over upper arm and weaving over/under lengthwise straps
    for k, sx in enumerate(strap_xs):
        for dx in (0, 1):
            x = sx + dx
            sag = 1 if 20 <= x <= 29 else 0
            yb = upper_arm_y(x)

            # Wrap loop over upper driftwood arm
            webbing.px(x, yb, yl[4] if dx == 0 else yl[3])
            webbing.px(x, yb + 1, yl[3] if dx == 0 else yl[2])
            webbing.px(x, yb + 2, yl[2])

            # Vertical strap segments between & across horizontal bands
            h_ranges = [
                (0, 11 + sag, 12 + sag),
                (1, 14 + sag, 16 + sag),
                (2, 18 + sag, 19 + sag),
            ]
            for y in range(yb + 3, 22):
                in_h = -1
                for h_idx, hy0, hy1 in h_ranges:
                    if hy0 <= y <= hy1:
                        in_h = h_idx
                        break
                if in_h == -1:
                    # Gap bridge between horizontal straps
                    webbing.px(x, y, yl[3] if dx == 0 else yl[2])
                else:
                    # Over/under basketweave check
                    v_over = ((k + in_h) % 2 == 0)
                    if v_over:
                        top_hl = (y == h_ranges[in_h][1])
                        if dx == 0:
                            c = yl[4] if (top_hl or x < 24) else yl[3]
                        else:
                            c = yl[3] if top_hl else yl[2]
                        webbing.px(x, y, c)
                    else:
                        # Horizontal strap passes over vertical strap; cast 1px shadow adjacent
                        if y == h_ranges[in_h][1] - 1 and y >= yb + 3:
                            webbing.px(x, y, yl[1])
                        if y == h_ranges[in_h][2] + 1 and y <= 21:
                            webbing.px(x, y, yl[1])

    # Subtle random ochre weave highlights so texture feels hand-loomed
    for _ in range(8):
        rx = rng.choice(strap_xs)
        ry = rng.randint(11, 18)
        if (rx, ry) in webbing.pixels and webbing.pixels[(rx, ry)] == yl[3]:
            webbing.px(rx, ry, yl[4])

    composite_layer(img, webbing, outline_color=yl[0])

    # 4. Front/lower forked driftwood arm, support foot & curled pale branch tip
    front_wood = PixelLayer(w, h)

    def lower_arm_y(x):
        if x <= 19:
            return 20
        if x <= 33:
            return 21
        return 20

    for x in range(11, 38):
        yf = lower_arm_y(x)
        bleach = x >= 30
        front_wood.px(x, yf, st[6] if (bleach or x % 7 == 0) else st[5])
        front_wood.px(x, yf + 1, st[5] if bleach else st[4])
        front_wood.px(x, yf + 2, st[3])
        front_wood.px(x, yf + 3, st[2] if x < 26 else st[1])

    # Stout front-right driftwood foot stub (x=34..36, y=24..27)
    for y in range(24, 28):
        front_wood.px(34, y, st[4] if y < 26 else st[3])
        front_wood.px(35, y, st[3] if y < 26 else st[2])
        front_wood.px(36, y, st[1])

    # Lower pale branch tip curling UP at the foot (x=38..44, y=11..23)
    lower_curl_pts = [
        (38, 20, st[5]), (38, 21, st[4]), (38, 22, st[3]), (38, 23, st[2]),
        (39, 19, st[5]), (39, 20, st[5]), (39, 21, st[4]), (39, 22, st[2]),
        (40, 19, st[5]), (40, 20, st[4]), (40, 21, st[3]), (40, 22, st[2]),
        (41, 18, st[6]), (41, 19, st[5]), (41, 20, st[4]), (41, 21, st[2]),
        (42, 16, st[6]), (42, 17, st[5]), (42, 18, st[5]), (42, 19, st[4]), (42, 20, st[2]),
        (43, 13, st[6]), (43, 14, st[6]), (43, 15, st[5]), (43, 16, st[5]), (43, 17, st[4]), (43, 18, st[3]),
        (44, 14, st[5]), (44, 15, st[4]), (44, 16, st[4]), (44, 17, st[3]),
        (43, 12, st[6]), (42, 11, st[6]), (42, 12, st[5]),
        (41, 11, st[6]), (41, 12, st[5]),
        (40, 12, st[6]), (40, 13, st[5]),
    ]
    for cx, cy, cc in lower_curl_pts:
        front_wood.px(cx, cy, cc)

    # Fuse left end of front arm smoothly into head trunk without seam outline
    trunk_fuse = {(x, y) for (x, y) in back_wood.pixels if x <= 12 and y >= 18}
    composite_layer(img, front_wood, outline_color=st[0], skip_outline=trunk_fuse)

    # 5. Front ochre strap loops wrapping over the lower driftwood arm
    front_loops = PixelLayer(w, h)
    web_join = set(webbing.pixels.keys())
    for sx in strap_xs:
        for dx in (0, 1):
            x = sx + dx
            yf = lower_arm_y(x)
            front_loops.px(x, yf, yl[4] if dx == 0 else yl[3])
            front_loops.px(x, yf + 1, yl[3] if dx == 0 else yl[2])
            front_loops.px(x, yf + 2, yl[2] if dx == 0 else yl[1])
            front_loops.px(x, yf + 3, yl[1])

    composite_layer(img, front_loops, outline_color=yl[0], skip_outline=web_join)
    _ = draw
    return img


def draw_split_pea_ration_bin():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(202)

    cd = PAL["cedar"]
    yl = PAL["yellow"]
    stl = PAL["steel"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under skids & recessed under-bin gap
    shadow = PixelLayer(w, h)
    shadow.rect(4, 28, 27, 30, asp[1])
    shadow.rect(5, 26, 26, 29, asp[0])
    shadow.px(4, 30, (0, 0, 0, 0))
    del shadow.pixels[(4, 30)]
    if (27, 30) in shadow.pixels:
        del shadow.pixels[(27, 30)]
    composite_layer(img, shadow, outline_color=None)

    # 2. Short pine skids (left x=6..8, right x=23..25, outlined to x=5..9 & x=22..26, y=25..29)
    skids = PixelLayer(w, h)
    for sx0, is_right in ((6, False), (23, True)):
        for dx in range(3):
            x = sx0 + dx
            # Top forward-jutting bevel of skid toe
            skids.px(x, 26, cd[4] if is_right and dx == 2 else cd[5])
            # Front end-grain face of short skid
            skids.px(x, 27, cd[3] if (is_right or dx == 2) else cd[4])
            skids.px(x, 28, cd[1] if (is_right and dx == 2) else cd[2])
    composite_layer(img, skids, outline_color=cd[0])

    # 3. Open pine lid propped up at back + bin side rims (x=4..27, y=3..14)
    back_box = PixelLayer(w, h)
    # Open lid top edge (y=3) & recessed underside planks (y=4..6)
    for x in range(5, 27):
        back_box.px(x, 3, cd[6] if x < 18 else cd[5])
        for y in range(4, 7):
            if x in (5, 26):
                c = cd[4] if x == 5 else cd[3]
            elif x in (10, 16, 21):
                c = cd[1]
            else:
                c = cd[3] if (x < 17 and y < 6) else cd[2]
            back_box.px(x, y, c)
        # Hinge seam between lid and back rim
        back_box.px(x, 7, cd[0])
        back_box.px(x, 8, cd[4] if x < 18 else cd[3])

    # Left & right side wall top planes (3/4 perspective depth y=8..13)
    for y in range(8, 14):
        back_box.px(4, y, cd[6] if y < 12 else cd[5])
        back_box.px(5, y, cd[5])
        back_box.px(6, y, cd[1])  # inner left wall shadow edge
        back_box.px(25, y, cd[2])  # inner right wall lit edge
        back_box.px(26, y, cd[5] if y < 11 else cd[4])
        back_box.px(27, y, cd[4] if y < 11 else cd[3])

    composite_layer(img, back_box, outline_color=cd[0])

    # Two small steel hinges on the open back lid
    for hx in (8, 22):
        img.putpixel((hx, 6), stl[4])
        img.putpixel((hx + 1, 6), stl[2])
        img.putpixel((hx, 7), stl[5])
        img.putpixel((hx + 1, 7), stl[3])
        img.putpixel((hx, 8), stl[2])
        img.putpixel((hx + 1, 8), stl[1])

    # 4. Yellow split peas heaped high inside the open bin & behind front scoop notch
    peas = PixelLayer(w, h)
    for x in range(6, 26):
        # Mound swells upward in center (x=9..22 crests at y=6..7)
        dist_c = abs(x - 15.5)
        if dist_c <= 3.5:
            y_crest = 6
        elif dist_c <= 6.5:
            y_crest = 7
        elif dist_c <= 8.5:
            y_crest = 8
        else:
            y_crest = 9

        for y in range(y_crest, 22):
            # Directional dome lighting from top-left peak (13.5, 9.5)
            dx = (x - 13.5) / 10.0
            dy = (y - 9.5) / 9.0
            d = math.sqrt(dx * dx + dy * dy)
            if d < 0.35:
                base_idx = 4
            elif d < 0.68:
                base_idx = 3
            elif d < 0.98:
                base_idx = 2
            else:
                base_idx = 1

            # Granular 2px split-pea texture clusters
            grain = ((x * 5 + y * 3) + rng.randint(0, 1)) % 5
            if grain == 0 and base_idx < 5:
                idx = base_idx + 1
            elif grain == 4 and base_idx > 1:
                idx = base_idx - 1
            else:
                idx = base_idx

            # Perimeter shadow against left inner wall
            if x <= 7 or (x <= 12 and y >= 14 and x - 9 <= (y - 13)):
                idx = max(1, idx - 1)

            peas.px(x, y, yl[idx])

    # Crisp split-pea highlights on upper-left mound crest
    for gx, gy in ((12, 8), (14, 7), (16, 8), (11, 10), (15, 10), (13, 12), (17, 11), (14, 15), (16, 14), (15, 17)):
        peas.px(gx, gy, yl[5])
        peas.px(gx + 1, gy + 1, yl[2])

    skip_pea_outline = {(x, y) for x in range(3, 29) for y in range(8, 23)} - {
        (x, 5) for x in range(10, 22)
    } - {(x, 6) for x in (9, 22)}
    composite_layer(img, peas, outline_color=yl[0], skip_outline=skip_pea_outline)

    # 5. Pine front board with a deep scoop-shaped U-notch in the center (x=10..21)
    def notch_top_y(x):
        if x < 10 or x > 21:
            return 13
        depth_map = {
            10: 14, 11: 16, 12: 18, 13: 19, 14: 20, 15: 20,
            16: 20, 17: 20, 18: 19, 19: 18, 20: 16, 21: 14,
        }
        return depth_map[x]

    front_wall = PixelLayer(w, h)
    for x in range(4, 28):
        yt = notch_top_y(x)
        for y in range(yt, 25):
            # Top rim / freshly cut beveled thickness of the deep scoop-shaped notch
            if y == yt:
                if x < 10:
                    c = cd[6]
                elif x > 21:
                    c = cd[5]
                elif x <= 12:
                    c = cd[3]  # left steep curve of scoop
                elif x >= 19:
                    c = cd[6]  # right curve catching top-left light
                else:
                    c = cd[6]  # upward-facing bottom curve of scoop notch
            else:
                # Corner stiles & horizontal pine planks
                if x in (4, 5):
                    c = cd[5] if x == 4 else cd[4]
                elif x in (26, 27):
                    c = cd[3] if x == 26 else cd[2]
                elif y in (17, 21):
                    # Horizontal plank seam
                    c = cd[2] if x < 20 else cd[1]
                elif y in (18, 22):
                    # Upper plank edge highlight
                    c = cd[5] if x < 21 else cd[4]
                else:
                    c = cd[4] if x < 19 else cd[3]
            front_wall.px(x, y, c)

    # Subtle pine wood grain streaks & small knot on front planks
    front_wall.hline(6, 9, 15, cd[5])
    front_wall.hline(12, 18, 23, cd[3])
    front_wall.px(23, 19, cd[2])
    front_wall.px(8, 23, cd[2])

    # Cast 1px shadow from left lip of scoop notch onto the yellow split peas behind it
    for sx, sy in ((10, 13), (11, 14), (11, 15), (12, 16), (12, 17), (13, 18)):
        img.putpixel((sx, sy), yl[1])

    composite_layer(img, front_wall, outline_color=cd[0])

    # Small iron corner brads on front pine stiles
    for bx in (4, 27):
        for by in (15, 23):
            img.putpixel((bx, by), stl[4] if bx == 4 else stl[2])

    _ = draw
    return img


def draw_trail_porridge_bucket():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(303)

    cp = PAL["aka"]
    cr = PAL["cream"]
    stl = PAL["steel"]
    wd = PAL["wood"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under wide copper pail & projecting front wooden bowl
    shadow = PixelLayer(w, h)
    shadow.ellipse(15.5, 25.8, 10.6, 2.6, asp[1])
    shadow.ellipse(15.5, 25.8, 9.2, 1.8, asp[0])
    shadow.ellipse(15.5, 28.4, 6.6, 2.0, asp[1])
    shadow.ellipse(15.5, 28.3, 5.2, 1.3, asp[0])
    composite_layer(img, shadow, outline_color=None)

    # 2. Wide copper pail body (tapered cylinder in 3/4 view, x=5..26, y=11..25)
    pail_body = PixelLayer(w, h)
    cx = 15.5
    for y in range(11, 26):
        t = (y - 11) / 11.0
        hw = 11.0 - 1.0 * min(1.0, t)  # tapers gently from 11.0 down to 10.0
        # Curved elliptical bottom chime below y=21
        for x in range(4, 28):
            dx = x - cx
            if y <= 21:
                inside = abs(dx) <= hw
            else:
                ey = (y - 21.2) / 3.9
                ex = dx / 10.0
                inside = (ex * ex + ey * ey) <= 1.0
            if not inside:
                continue

            u = dx / max(1.0, hw)
            if u < -0.76:
                c = cp[3]
            elif u < -0.54:
                c = cp[5]
            elif u < -0.24:
                c = cp[7] if (-0.42 <= u <= -0.32 and 14 <= y <= 22) else cp[6]
            elif u < 0.14:
                c = cp[5]
            elif u < 0.46:
                c = cp[4]
            elif u < 0.74:
                c = cp[2]
            else:
                c = cp[1]

            # Riveted horizontal copper belly band following cylinder curvature
            band_y = int(round(18.2 + 1.8 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))))
            if y == band_y - 1:
                c = cp[2] if u > -0.2 else cp[3]
            elif y == band_y:
                c = cp[7] if (-0.55 <= u <= -0.20) else (cp[5] if u < 0.35 else cp[3])

            pail_body.px(x, y, c)

    # Copper rivets along side belly hoop
    pail_body.px(7, 19, cp[7])
    pail_body.px(8, 19, cp[2])
    pail_body.px(23, 19, cp[4])
    pail_body.px(24, 19, cp[1])

    composite_layer(img, pail_body, outline_color=cp[0])

    # 3. Rolled oval copper top rim & pale oat porridge (cx=15.5, cy=11.5)
    rim_layer = PixelLayer(w, h)
    rcx, rcy = 15.5, 11.5
    orx, ory = 11.6, 4.3
    irx, iry = 9.8, 2.9

    for y in range(6, 17):
        for x in range(3, 29):
            od = ((x - rcx) / orx) ** 2 + ((y - rcy) / ory) ** 2
            if od > 1.0:
                continue
            idist = ((x - rcx) / irx) ** 2 + ((y - rcy) / (iry + 0.35)) ** 2
            u = (x - rcx) / orx
            v = (y - rcy) / ory
            if idist > 1.0:
                # Rolled metallic copper rim
                if u + v < -0.35:
                    c = cp[7]
                elif u < 0.15 and v > 0.2:
                    c = cp[6]
                elif u < 0.45:
                    c = cp[5]
                elif u < 0.78:
                    c = cp[4]
                else:
                    c = cp[3]
                rim_layer.px(x, y, c)
            else:
                # Inner upper copper lip above porridge level (y=8..9 at back)
                back_lip_y = rcy - iry * math.sqrt(max(0.0, 1.0 - ((x - rcx) / irx) ** 2))
                if y < back_lip_y + 1.05:
                    # Inner copper wall: shaded on left, catching light on right
                    rim_layer.px(x, y, cp[2] if x < 15 else (cp[4] if x < 21 else cp[5]))
                else:
                    # Thick creamy pale oat porridge
                    pu = (x - 13.5) / 9.5
                    pv = (y - 11.0) / 3.0
                    pd = math.sqrt(pu * pu + pv * pv)
                    if pd < 0.45:
                        c = cr[5]
                    elif pd < 0.85:
                        c = cr[4]
                    else:
                        c = cr[3]
                    # Subtle meniscus shading along inner copper rim
                    if idist > 0.80:
                        c = cr[2] if x < 14 else cr[3]
                    rim_layer.px(x, y, c)

    # Chunky oatmeal texture swirls & pale oat highlights inside porridge
    oat_flecks = [
        (10, 11, cr[6]), (11, 11, cr[5]), (11, 12, cr[2]),
        (14, 10, cr[6]), (15, 10, cr[5]), (15, 11, cr[3]),
        (18, 11, cr[5]), (19, 11, cr[6]), (19, 12, cr[2]),
        (13, 12, cr[6]), (14, 13, cr[3]), (17, 13, cr[5]),
        (21, 12, cr[5]), (22, 12, cr[2]), (9, 12, cr[5]),
    ]
    for ox, oy, oc in oat_flecks:
        if (ox, oy) in rim_layer.pixels:
            rim_layer.px(ox, oy, oc)
    for _ in range(4):
        rx = rng.randint(10, 21)
        ry = rng.randint(10, 13)
        if (rx, ry) in rim_layer.pixels and rim_layer.pixels[(rx, ry)] == cr[4]:
            rim_layer.px(rx, ry, cr[5])

    # Under-rim shadow on front face of copper pail
    for x in range(6, 26):
        span = 1.0 - ((x - rcx) / orx) ** 2
        if span > 0:
            yb = int(round(rcy + ory * math.sqrt(span))) + 1
            if (x, yb) in pail_body.pixels:
                img.putpixel((x, yb), cp[1] if x > 15 else cp[2])

    composite_layer(img, rim_layer, outline_color=cp[0])

    # 4. Thick forged steel bail raised cleanly above the oval rim + side lug ears
    bail = PixelLayer(w, h)
    bcx, bcy = 15.5, 11.2
    brx, bry = 12.2, 8.6

    # Side lug ears riveted to left & right sides of rim
    for lx in (3, 28):
        for ly in range(10, 13):
            bail.px(lx, ly, stl[4] if ly == 10 else (stl[3] if lx == 3 else stl[2]))

    # Thick 2px arched bail core rising above rim to y=2..3 (outlined at y=1 and y=4, leaving gap at y=5!)
    for y in range(2, 12):
        for x in range(3, 29):
            nx = (x - bcx) / brx
            ny = (y - bcy) / bry
            r = math.sqrt(nx * nx + ny * ny)
            if 0.84 <= r <= 1.03 and y <= 11:
                is_outer = r >= 0.935
                if is_outer:
                    c = stl[6] if (x <= 18 and y <= 6) else (stl[5] if x <= 23 else stl[4])
                else:
                    c = stl[4] if x <= 14 else (stl[3] if x <= 22 else stl[2])
                bail.px(x, y, c)

    # Reinforced grip collar at top center of the thick bail (x=13..18, y=2..3)
    for gx in range(13, 19):
        bail.px(gx, 2, stl[6] if gx < 17 else stl[5])
        bail.px(gx, 3, stl[4] if gx < 17 else stl[3])

    composite_layer(img, bail, outline_color=stl[0])
    # Copper rivet pins on left & right lug ears
    img.putpixel((3, 12), cp[6])
    img.putpixel((28, 12), cp[4])

    # 5. Hinged wooden serving bowl tipped out at the front (x=9..22, y=17..29)
    # Cast dark shadow onto front of copper pail behind/around the projecting bowl
    for sy in range(18, 26):
        for sx in range(8, 24):
            if img.getpixel((sx, sy))[3] == 255 and (sx, sy) in pail_body.pixels:
                if 9 <= sx <= 23:
                    img.putpixel((sx, sy), cp[1] if sx < 21 else cp[0])

    # Twin steel hinge brackets connecting front copper wall (y=17) to wooden bowl back lip (y=19)
    hinges = PixelLayer(w, h)
    for hx in (12, 18):
        for dx in (0, 1):
            hinges.px(hx + dx, 17, stl[4] if dx == 0 else stl[3])
            hinges.px(hx + dx, 18, stl[6] if dx == 0 else stl[5])  # bright hinge knuckle pin
            hinges.px(hx + dx, 19, stl[3] if dx == 0 else stl[2])
    composite_layer(img, hinges, outline_color=stl[0])

    # Carved wooden serving bowl tipped forward out from the front of the pail
    bowl = PixelLayer(w, h)
    wcx, wcy = 15.5, 22.0

    # Exterior rounded bowl belly & short turned base (y=22..28)
    for y in range(22, 29):
        if y <= 27:
            ey = (y - 22.0) / 5.8
            hw = 5.7 * math.sqrt(max(0.0, 1.0 - ey * ey * 0.72))
        else:
            hw = 3.2  # short turned foot ring at y=28
        for x in range(10, 22):
            dx = x - wcx
            if abs(dx) <= hw:
                u = dx / max(1.0, hw)
                if y == 28:
                    c = wd[3] if u < 0 else wd[1]
                elif u < -0.45:
                    c = wd[6] if y <= 25 else wd[5]
                elif u < 0.05:
                    c = wd[5] if y <= 25 else wd[4]
                elif u < 0.50:
                    c = wd[3]
                else:
                    c = wd[2] if u < 0.80 else wd[1]
                bowl.px(x, y, c)

    # Tipped-out oval wooden rim & concave hollow bowl interior (cx=15.5, cy=21.8)
    b_orx, b_ory = 5.8, 2.7
    b_irx, b_iry = 4.3, 1.7
    for y in range(19, 26):
        for x in range(10, 22):
            od = ((x - wcx) / b_orx) ** 2 + ((y - 21.8) / b_ory) ** 2
            if od > 1.0:
                continue
            idist = ((x - wcx) / b_irx) ** 2 + ((y - 21.8) / b_iry) ** 2
            u = (x - wcx) / b_orx
            v = (y - 21.8) / b_ory
            if idist > 1.0:
                # Carved wooden rim lip
                if u + v < -0.2:
                    c = wd[6]
                elif v > 0.3 and u < 0.2:
                    c = wd[6]
                elif u < 0.45:
                    c = wd[5]
                else:
                    c = wd[4]
                bowl.px(x, y, c)
            else:
                # Inverse concave hollow bowl shading: dark under top-left overhang, lit on lower-right floor
                iu = (x - wcx) / b_irx
                iv = (y - 21.8) / b_iry
                if iu + iv < -0.25:
                    c = wd[1]
                elif iu + iv < 0.30:
                    c = wd[2]
                elif iu + iv < 0.85:
                    c = wd[3]
                else:
                    c = wd[4]
                bowl.px(x, y, c)

    composite_layer(img, bowl, outline_color=wd[0])

    # Re-assert hinge lower knuckles clipping cleanly onto the back wooden rim
    for hx in (12, 18):
        img.putpixel((hx, 19), stl[5])
        img.putpixel((hx + 1, 19), stl[3])

    _ = draw
    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    pix = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    out_base = pathlib.Path(out_dir)

    sprites = [
        ("fa-forked-camp-lounger", (48, 32), draw_forked_camp_lounger()),
        ("fa-split-pea-ration-bin", (32, 32), draw_split_pea_ration_bin()),
        ("fa-trail-porridge-bucket", (32, 32), draw_trail_porridge_bucket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_base), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()