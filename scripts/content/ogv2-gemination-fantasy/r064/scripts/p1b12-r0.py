import math
import os
import pathlib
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, col)

    def line(self, x0, y0, x1, y1, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_points(self, cx, cy, rx, ry):
        pts = set()
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    pts.add((x, y))
        return pts

    def fill_ellipse(self, cx, cy, rx, ry, col):
        for x, y in self.ellipse_points(cx, cy, rx, ry):
            self.set(x, y, col)

    def poly_points(self, verts):
        pts = set()
        ys = [v[1] for v in verts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(verts)
        for y in range(y_min, y_max + 1):
            py = y + 0.01
            xs = []
            for i in range(n):
                x1, y1 = verts[i]
                x2, y2 = verts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i])))
                xb = min(self.w - 1, int(math.floor(xs[i + 1])))
                for x in range(xa, xb + 1):
                    pts.add((x, y))
        return pts

    def region_border(self, region):
        border = set()
        for x, y in region:
            if (
                (x - 1, y) not in region
                or (x + 1, y) not in region
                or (x, y - 1) not in region
                or (x, y + 1) not in region
            ):
                border.add((x, y))
        return border

    def outline_around(self, pts, outline_col, only_empty=False):
        for x, y in pts:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in pts and 0 <= nx < self.w and 0 <= ny < self.h:
                    if not only_empty or self.get(nx, ny)[3] == 0:
                        self.set(nx, ny, outline_col)


def draw_snowbound_wicker_pram():
    c = SpriteCanvas(48, 32)
    cw = RAMPS["coolwhite"]
    wh = RAMPS["white"]
    cd = RAMPS["cedar"]
    cr = RAMPS["cream"]
    mp = RAMPS["maple"]
    ak = RAMPS["aka"]
    st = RAMPS["steel"]
    pv = RAMPS["pavement"]
    yl = RAMPS["yellow"]

    # 1. Ground contact shadow under snowbank
    c.fill_ellipse(24.0, 28.6, 20.5, 2.2, pv[1])
    c.fill_ellipse(24.0, 28.8, 17.5, 1.5, pv[0])

    # 2. Rear snowbank layer (behind undercarriage & upper wheels)
    back_snow = set()
    for x in range(3, 45):
        top_y = int(round(20.6 + 0.9 * math.sin(x * 0.25) + (1.2 if x < 7 or x > 41 else 0.0)))
        for y in range(top_y, 28):
            back_snow.add((x, y))
    back_border = c.region_border(back_snow)
    for x, y in back_snow:
        if (x, y) in back_border:
            c.set(x, y, cw[0])
        elif 11 <= x <= 39 and y >= 21:
            # Cast shadow of pram carriage onto snow
            c.set(x, y, cw[1] if 14 <= x <= 37 else cw[2])
        elif y <= 21:
            c.set(x, y, cw[5] if x < 24 else cw[4])
        else:
            c.set(x, y, cw[3])

    # 3. Rear wheels peeking in 3/4 depth + leaf springs
    for rcx in (14, 32):
        for a_deg in range(180, 360, 6):
            rad = math.radians(a_deg)
            rx = int(round(rcx + 4.0 * math.cos(rad)))
            ry = int(round(22.0 + 3.5 * math.sin(rad)))
            c.set(rx, ry, st[0])
            rx2 = int(round(rcx + 3.0 * math.cos(rad)))
            ry2 = int(round(22.0 + 2.6 * math.sin(rad)))
            c.set(rx2, ry2, st[2])
    # Leaf springs under carriage
    for sx, sy in ((14, 21), (15, 22), (16, 23), (18, 22), (19, 21)):
        c.set(sx, sy, st[1])
        c.set(sx, sy + 1, st[0])
    for sx, sy in ((32, 21), (33, 22), (34, 23), (36, 22), (37, 21)):
        c.set(sx, sy, st[1])
        c.set(sx, sy + 1, st[0])

    # 4. Push handlebar on the left (3/4 paired curved bars + cream porcelain grip)
    rear_bar = [(11, 16), (10, 15), (9, 13), (8, 11), (7, 9), (6, 7), (5, 6)]
    front_bar = [(11, 18), (9, 17), (8, 15), (7, 13), (6, 11), (5, 9), (4, 8), (3, 7)]
    c.outline_around(set(rear_bar), st[0], only_empty=True)
    for bx, by in rear_bar:
        c.set(bx, by, st[2])
    c.outline_around(set(front_bar), st[0])
    for i, (bx, by) in enumerate(front_bar):
        c.set(bx, by, st[5] if i > 3 else st[4])

    # Turned cream grip connecting top of bars
    grip_pts = {(3, 6), (4, 6), (5, 5), (4, 5), (3, 7), (4, 7)}
    c.outline_around(grip_pts, cr[0])
    c.set(4, 5, cr[6])
    c.set(5, 5, cr[5])
    c.set(3, 6, cr[6])
    c.set(4, 6, cr[5])
    c.set(3, 7, cr[3])
    c.set(4, 7, cr[2])

    # 5. Deep Wicker Basket (front/side gondola body + 3/4 top rim)
    hull = set()
    for y in range(11, 22):
        t = max(0.0, (y - 12.0) / 9.0)
        xl = int(round(10.0 + 4.8 * (t ** 1.6)))
        xr = int(round(40.0 - 5.2 * (t ** 1.6)))
        for x in range(xl, xr + 1):
            hull.add((x, y))
    rim_outer = c.ellipse_points(25.0, 10.2, 15.6, 3.8)
    basket_all = hull | rim_outer
    basket_border = c.region_border(basket_all)

    for x, y in basket_all:
        if (x, y) in basket_border:
            c.set(x, y, cd[0])
            continue
        # Horizontal rolled wicker trim band across mid-body
        if y == 15:
            if x < 21:
                c.set(x, y, cd[6] if x % 2 == 0 else cd[5])
            elif x < 32:
                c.set(x, y, cd[5] if x % 2 == 0 else cd[4])
            else:
                c.set(x, y, cd[3] if x % 2 == 0 else cd[2])
        elif y == 16:
            # Crisp shadow crease right beneath rolled band
            c.set(x, y, cd[1] if x > 30 else cd[2])
        else:
            # Woven basketweave texture + cylindrical top-left lighting
            weave = ((x + y) % 2 == 0)
            cross = (((x // 2) + y) % 3 == 0)
            if x < 18 and y < 19:
                shade = 5 if weave else (6 if cross else 4)
            elif x < 29 and y < 20:
                shade = 4 if weave else (5 if cross else 3)
            elif x < 35 and y < 20:
                shade = 3 if weave else 2
            else:
                shade = 2 if weave else 1
            if y >= 20:
                shade = max(1, shade - 1)
            c.set(x, y, cd[shade])

    # Braided outer wicker rim top highlights
    for x, y in rim_outer:
        if (x, y) not in basket_border:
            if y <= 8 and x < 32:
                c.set(x, y, cd[6] if (x + y) % 2 == 0 else cd[5])
            elif y >= 13:
                c.set(x, y, cd[5] if x < 26 else cd[4])

    # 6. Empty cream-lined basket interior visible from 3/4 above
    liner_outer = c.ellipse_points(24.2, 10.2, 13.6, 2.9)
    for x, y in liner_outer:
        # Inner cavity shading showing empty quilted basin + recessed floor
        nx = (x - 24.2) / 13.6
        ny = (y - 10.2) / 2.9
        if ny < -0.35:
            # Far inner vertical basket lining wall with vertical quilt pleats
            pleat = (x % 3 == 0)
            if x < 24:
                c.set(x, y, cr[3] if pleat else cr[5])
            else:
                c.set(x, y, cr[2] if pleat else cr[4])
        elif ny < 0.45:
            # Deep empty floor of pram + small unoccupied cream head-pillow at left
            if 13 <= x <= 18 and -0.2 <= ny <= 0.45:
                c.set(x, y, cr[6] if (x < 16 and y <= 10) else cr[5])
            elif x == 19 and -0.2 <= ny <= 0.45:
                c.set(x, y, cr[2])  # pillow seam shadow showing empty bed beside it
            else:
                # Quilted empty bottom mattress pad
                seam = (x == 12 or y == 9)
                q = ((x + y) % 4 == 0)
                c.set(x, y, cr[2] if seam else (cr[3] if q else cr[4]))
        else:
            # Near inner lip rising to meet rim ruffle
            c.set(x, y, cr[6] if x < 26 else cr[5])

    # Dainty cream fabric liner trim folded over the front wicker rim
    for x in range(12, 34):
        ry = 13 if 15 <= x <= 31 else 12
        c.set(x, ry, cr[6] if x < 25 else cr[5])
        if x % 3 != 1 and 14 <= x <= 32:
            c.set(x, ry + 1, cr[4] if x < 26 else cr[3])
    # Subtle outline ticks separating liner edge cleanly
    for x in (11, 12):
        c.set(x, 10, cr[1])

    # 7. Folded Burgundy Hood at right end of pram (3 accordion pleats + cream inner lining)
    hood_lobe1 = c.poly_points([(31, 12), (33, 5), (38, 3), (41, 5), (36, 12)])
    hood_lobe2 = c.poly_points([(32, 13), (38, 5), (43, 6), (44, 9), (37, 13)])
    hood_lobe3 = c.poly_points([(33, 14), (40, 8), (45, 10), (45, 13), (38, 14)])
    hood_all = hood_lobe1 | hood_lobe2 | hood_lobe3
    hood_border = c.region_border(hood_all)

    for x, y in hood_all:
        if (x, y) in hood_border:
            c.set(x, y, mp[0])
            continue
        # Accordion pleat shading across the 3 folded ribs
        if (x, y) in hood_lobe3 and (x, y) not in hood_lobe2:
            if y <= 10:
                c.set(x, y, mp[4] if x < 43 else mp[3])
            elif y == 11:
                c.set(x, y, mp[3])
            else:
                c.set(x, y, mp[1] if x > 41 else mp[2])
        elif (x, y) in hood_lobe2 and (x, y) not in hood_lobe1:
            if y <= 7:
                c.set(x, y, mp[5] if x < 41 else mp[4])
            elif y <= 9:
                c.set(x, y, mp[3])
            else:
                c.set(x, y, mp[1])
        else:
            # Uppermost/innermost folded burgundy rib
            if x <= 33 and 6 <= y <= 11:
                # Cream inner hood lining visible along front-left arch
                c.set(x, y, cr[5] if y < 9 else cr[3])
            elif y <= 5:
                c.set(x, y, mp[5] if x < 38 else mp[4])
            elif y <= 8:
                c.set(x, y, mp[4] if x < 37 else mp[3])
            else:
                c.set(x, y, ak[2] if x < 36 else mp[2])

    # Crease lines separating the 3 folded burgundy pleats
    c.line(35, 12, 41, 6, mp[0])
    c.line(36, 13, 43, 9, mp[0])
    # Brass/steel folding hood stretcher hinge bracket
    c.set(33, 12, yl[4])
    c.set(34, 12, st[5])
    c.set(35, 11, st[4])
    c.set(33, 13, mp[0])

    # 8. Front spoked wheels (upper halves above y=24; hubs right at snow surface y=24)
    for wcx in (16, 35):
        for y in range(18, 26):
            for x in range(wcx - 6, wcx + 7):
                d = math.hypot(x - wcx, y - 24.0)
                if 4.3 <= d <= 5.4 and y <= 24:
                    c.set(x, y, st[0])
                elif 3.3 <= d < 4.3 and y <= 24:
                    c.set(x, y, st[5] if (x <= wcx and y <= 21) else st[3])
        # Spokes above snow level
        c.vline(wcx, 20, 23, st[3])
        c.set(wcx - 2, 22, st[3])
        c.set(wcx - 3, 23, st[2])
        c.set(wcx + 2, 22, st[2])
        c.set(wcx + 3, 23, st[2])

    # 9. Foreground snowdrifts burying wheels right up to their hubs (y=24)
    fg_snow = set()
    for x in range(2, 46):
        # Snow line sits right at hub level y=24..25 at wheels (x=16, 35) and swells softly between/beside
        d1 = abs(x - 16)
        d2 = abs(x - 35)
        if d1 <= 4 or d2 <= 4:
            top_y = 25 if (d1 <= 1 or d2 <= 1) else 24
        elif 21 <= x <= 30:
            top_y = 23 if 24 <= x <= 27 else 24
        elif 5 <= x <= 10 or 40 <= x <= 43:
            top_y = 23
        else:
            top_y = 24 if 3 <= x <= 44 else 25
        bot_y = 28 if (4 <= x <= 43) else 27
        if 10 <= x <= 39:
            bot_y = 29
        for y in range(top_y, bot_y + 1):
            fg_snow.add((x, y))

    fg_border = c.region_border(fg_snow)
    for x, y in fg_snow:
        if (x, y) in fg_border:
            # Crisp dark coolwhite outline on outer/bottom edges, bright snow crest on top
            if (x, y - 1) not in fg_snow and y <= 25 and 3 < x < 44:
                c.set(x, y, wh[6] if x % 5 != 0 else cw[5])
            else:
                c.set(x, y, cw[0])
        else:
            # Sculpted snow mound volume
            if (x, y - 1) in fg_border and y <= 26:
                c.set(x, y, cw[5])
            elif y >= 28 or x > 38:
                c.set(x, y, cw[2])
            elif abs(x - 16) <= 3 or abs(x - 35) <= 3:
                # Subtle snow hollow pressed around wheel tires
                c.set(x, y, cw[3])
            else:
                c.set(x, y, cw[4])

    # Re-stamp gleaming wheel hubs right at the snow surface (y=23..24) so "up to its wheel hubs" reads unmistakably
    for wcx in (16, 35):
        c.rect(wcx - 1, 23, wcx + 1, 24, st[0])
        c.set(wcx, 23, st[6])
        c.set(wcx, 24, cr[6])
        # Little tuft of snow clinging beside hub
        c.set(wcx - 2, 24, wh[6])
        c.set(wcx + 2, 24, cw[4])

    return c.img


def draw_mitten_backed_settee():
    c = SpriteCanvas(48, 32)
    rd = RAMPS["red"]
    mp = RAMPS["maple"]
    cr = RAMPS["cream"]
    cd = RAMPS["cedar"]
    pv = RAMPS["pavement"]

    # 1. Soft opaque contact shadow beneath feet and loveseat
    c.fill_ellipse(23.5, 28.5, 19.5, 2.0, pv[1])
    c.fill_ellipse(23.5, 28.6, 15.5, 1.3, pv[0])

    # 2. Four short birch feet (2 rear peeking outward in 3/4 view + 2 sturdy front feet) + birch rail
    # Rear-left birch foot (x=5..7, y=23..26)
    c.rect(5, 23, 7, 26, cd[0])
    c.vline(6, 23, 25, cr[3])
    c.set(6, 24, cd[3])

    # Rear-right birch foot (x=40..42, y=23..26)
    c.rect(40, 23, 42, 26, cd[0])
    c.vline(41, 23, 25, cr[2])
    c.set(41, 24, cd[2])

    # Birch under-rail / apron supporting cushion (x=8..39, y=24..25)
    c.hline(8, 39, 25, cd[0])
    for x in range(8, 40):
        c.set(x, 24, cr[4] if x < 22 else (cr[3] if x < 34 else cd[4]))
    for gx in (15, 25, 32):
        c.set(gx, 24, cd[2])  # birch bark lenticel flecks

    # Front-left short birch foot (x=9..12, y=24..29)
    fl_foot = {(x, y) for x in range(9, 13) for y in range(24, 29)} | {(10, 29), (11, 29)}
    for x, y in fl_foot:
        if x in (9, 12) or y == 29 or (y == 28 and x in (9, 12)):
            c.set(x, y, cd[0])
        else:
            c.set(x, y, cr[6] if x == 10 else cr[4])
    c.set(10, 26, cd[3])  # birch grain mark

    # Front-right short birch foot (x=35..38, y=24..29)
    fr_foot = {(x, y) for x in range(35, 39) for y in range(24, 29)} | {(36, 29), (37, 29)}
    for x, y in fr_foot:
        if x in (35, 38) or y == 29 or (y == 28 and x in (35, 38)):
            c.set(x, y, cd[0])
        else:
            c.set(x, y, cr[4] if x == 36 else cd[4])
    c.set(37, 26, cd[2])

    # 3. Two upright red wool mittens forming the loveseat back (x=10..37, y=2..17)
    left_mitten = c.ellipse_points(16.5, 7.5, 6.8, 5.5) | {
        (x, y) for x in range(10, 24) for y in range(7, 17)
    }
    right_mitten = c.ellipse_points(30.5, 7.5, 6.8, 5.5) | {
        (x, y) for x in range(24, 38) for y in range(7, 17)
    }

    for side, mitten, cx in (("L", left_mitten, 16.5), ("R", right_mitten, 30.5)):
        border = c.region_border(mitten)
        for x, y in mitten:
            if (x, y) in border:
                # Center cleft between the two mittens gets deep wool shadow
                if (side == "L" and x == 23 and 6 <= y <= 15) or (side == "R" and x == 24 and 6 <= y <= 15):
                    c.set(x, y, rd[0] if y < 10 else mp[1])
                else:
                    c.set(x, y, rd[0])
                continue

            # 3/4 Top Plane of upright cushioned wool mitten (top 3-4 px below arch)
            arch_top = 7.5 - 5.5 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 6.8) ** 2))
            depth_from_top = y - arch_top

            if depth_from_top <= 3.0:
                # Top thickness plane lit from top-left
                if x - cx < 1.5:
                    c.set(x, y, rd[5] if depth_from_top < 1.8 else rd[4])
                else:
                    c.set(x, y, rd[4] if depth_from_top < 1.8 else rd[3])
            elif depth_from_top <= 3.9:
                # Front crown ridge separating top plane from vertical wool front face
                c.set(x, y, rd[4] if x < cx + 2 else rd[3])
            elif y >= 14:
                # Cozy ribbed wool cuff band at base of mitten
                rib = (x % 2 == 0)
                c.set(x, y, rd[3] if rib else rd[1])
            else:
                # Vertical front wool face with cable-knit stitch texture
                dx = x - cx
                base = 3 if dx < -1.0 else (2 if dx < 3.5 else 1)
                if side == "L" and dx < 1.0:
                    base = min(4, base + 1)
                # Knit V-stitch texture columns
                col_mod = int(x - (11 if side == "L" else 25)) % 4
                if col_mod == 1 and y % 2 == 0:
                    shade = min(4, base + 1)
                elif col_mod == 2 and y % 2 == 1:
                    shade = max(1, base - 1)
                else:
                    shade = base
                c.set(x, y, rd[shade])

    # 4. Outward-curling thumbs on outer sides above the ends of the cream cushion
    left_thumb_poly = [
        (11, 15), (11, 11), (8, 8), (4, 8), (2, 10), (2, 13), (4, 15), (9, 16)
    ]
    left_thumb = c.poly_points(left_thumb_poly) | c.ellipse_points(5.0, 11.2, 3.2, 3.0)
    right_thumb = {(47 - x, y) for (x, y) in left_thumb}

    # Draw left curling thumb
    lt_border = c.region_border(left_thumb)
    for x, y in left_thumb:
        if (x, y) in lt_border:
            # Soft wool merge where thumb joins left mitten body
            if x >= 10 and 12 <= y <= 15:
                c.set(x, y, rd[1])
            else:
                c.set(x, y, rd[0])
        else:
            if y <= 10:
                c.set(x, y, rd[5] if x <= 6 else rd[4])
            elif y <= 12:
                c.set(x, y, rd[4] if x <= 5 else rd[3])
            else:
                c.set(x, y, rd[2] if x <= 6 else rd[1])
    # Spiral curl crease inside left thumb so outward curl reads unmistakably
    for cx_p, cy_p, col in ((6, 12, rd[0]), (7, 11, rd[0]), (5, 13, rd[1]), (8, 12, rd[1])):
        c.set(cx_p, cy_p, col)

    # Draw right curling thumb
    rt_border = c.region_border(right_thumb)
    for x, y in right_thumb:
        if (x, y) in rt_border:
            if x <= 37 and 12 <= y <= 15:
                c.set(x, y, rd[1])
            else:
                c.set(x, y, rd[0])
        else:
            if y <= 10:
                c.set(x, y, rd[4] if x <= 42 else rd[3])
            elif y <= 12:
                c.set(x, y, rd[3] if x <= 41 else rd[2])
            else:
                c.set(x, y, rd[1])
    # Spiral curl crease inside right thumb
    for cx_p, cy_p, col in ((41, 12, rd[0]), (40, 11, rd[0]), (42, 13, rd[1]), (39, 12, rd[1])):
        c.set(cx_p, cy_p, col)

    # 5. Continuous cream cushion (3/4 top seat plane y=15..19 + plump front bolster face y=20..24)
    cushion = set()
    for y in range(15, 25):
        if y == 15:
            xl, xr = 8, 39
        elif y <= 17:
            xl, xr = 7, 40
        elif y <= 23:
            xl, xr = 6, 41
        else:
            xl, xr = 7, 40
        for x in range(xl, xr + 1):
            cushion.add((x, y))

    cush_border = c.region_border(cushion)
    for x, y in cushion:
        if (x, y) in cush_border:
            # Back seam against red mittens gets soft warm contact shadow
            if y == 15 and 10 <= x <= 37:
                c.set(x, y, cr[1])
            else:
                c.set(x, y, cr[0])
            continue

        if y <= 19:
            # 3/4 Top seat plane
            if y == 16 and 9 <= x <= 38:
                # Contact shadow directly in front of wool mittens & thumbs
                c.set(x, y, cr[3] if 11 <= x <= 36 else cr[2])
            elif x < 24:
                c.set(x, y, cr[6] if y >= 18 else cr[5])
            elif x < 36:
                c.set(x, y, cr[5])
            else:
                c.set(x, y, cr[4])
        elif y == 20:
            # Top piped bolster welt separating top plane from front face
            c.set(x, y, cr[6] if x < 31 else (cr[5] if x < 38 else cr[3]))
        elif y <= 22:
            # Plump continuous front face of cushion
            if x < 18:
                c.set(x, y, cr[5])
            elif x < 34:
                c.set(x, y, cr[4])
            elif x < 39:
                c.set(x, y, cr[3])
            else:
                c.set(x, y, cr[2])
        else:
            # Rounded bottom roll of cushion (y=23)
            c.set(x, y, cr[3] if x < 25 else (cr[2] if x < 37 else cr[1]))

    # Subtle plush button-tufts on continuous seat top plane
    for tx in (15, 24, 32):
        c.set(tx, 18, cr[3])
        c.set(tx + 1, 18, cr[4])
        c.set(tx, 19, cr[6])

    return c.img


def draw_ice_festival_gramophone():
    c = SpriteCanvas(32, 48)
    cr = RAMPS["cream"]
    cd = RAMPS["cedar"]
    ku = RAMPS["kuro"]
    wh = RAMPS["white"]
    cw = RAMPS["coolwhite"]
    gl = RAMPS["glass"]
    bl = RAMPS["blue"]
    st = RAMPS["steel"]
    rd = RAMPS["red"]
    yl = RAMPS["yellow"]
    pv = RAMPS["pavement"]

    # 1. Soft opaque contact shadow beneath squat birch cabinet
    c.fill_ellipse(13.5, 44.6, 11.5, 1.8, pv[1])
    c.fill_ellipse(13.5, 44.7, 9.0, 1.2, pv[0])

    # 2. Squat birch cabinet (x=3..24, y=25..44)
    # 3/4 Top deck plane: y=25..33 (9px tall); Front face: y=34..44 (11px tall)
    cab = set()
    for y in range(25, 43):
        xl, xr = (4, 23) if y == 25 else (3, 24)
        for x in range(xl, xr + 1):
            cab.add((x, y))
    # Two squat birch corner bracket feet at y=43..44
    for y in (43, 44):
        for x in range(4, 9):
            cab.add((x, y))
        for x in range(19, 24):
            cab.add((x, y))

    cab_border = c.region_border(cab)
    for x, y in cab:
        if (x, y) in cab_border:
            c.set(x, y, cd[0])
            continue

        if y <= 33:
            # 3/4 Top Plane of birch cabinet
            if y == 26 or x == 4:
                c.set(x, y, cr[6])
            elif y == 33:
                # Front mitered top edge highlight
                c.set(x, y, cr[6] if x < 18 else cr[5])
            elif x >= 22:
                c.set(x, y, cr[4])
            else:
                c.set(x, y, cr[5])
        elif y == 34:
            # Molded top cornice overhang
            c.set(x, y, cr[5] if x < 16 else (cr[4] if x < 21 else cd[5]))
        elif y == 35:
            # Shadow line directly under cornice
            c.set(x, y, cd[3] if x < 19 else cd[2])
        elif y <= 41:
            # Front cabinet face: birch corner posts + recessed slatted speaker panel
            if x <= 5:
                c.set(x, y, cr[5] if x == 4 else cr[4])
            elif x >= 22:
                c.set(x, y, cd[4] if x == 22 else cd[3])
            elif x == 6 or y == 36:
                c.set(x, y, cd[4])  # recessed panel inner shadow bevel
            elif x == 21 or y == 41:
                c.set(x, y, cr[5])  # bottom/right inner bevel catch-light
            else:
                # Recessed birch front panel with carved vertical grille slots
                if x in (9, 12, 15, 18) and 37 <= y <= 40:
                    c.set(x, y, cd[1])
                elif x in (10, 13, 16, 19) and 37 <= y <= 40:
                    c.set(x, y, cr[5])
                else:
                    c.set(x, y, cr[4] if x < 16 else cr[3])
        else:
            # Lower plinth & squat birch corner feet (y=42..44)
            c.set(x, y, cr[4] if x < 14 else (cr[3] if x < 20 else cd[4]))

    # Subtle horizontal birch bark/grain flecks on cabinet
    for bx, by in ((5, 38), (7, 27), (21, 31), (8, 42), (20, 39)):
        c.set(bx, by, cd[3])

    # 3. White crank projecting from right side of squat birch cabinet (x=24..30, y=31..38)
    # Small shadow cast onto cabinet side
    c.set(23, 38, cd[2])
    c.set(23, 39, cd[2])

    crank_core = {
        (24, 37), (25, 37), (26, 37), (27, 37),
        (27, 36), (27, 35), (27, 34), (27, 33), (27, 32),
        (28, 32), (29, 32), (28, 31), (29, 31),
    }
    c.outline_around(crank_core, wh[0])
    # Mounting escutcheon on cabinet wall
    c.set(24, 36, wh[3])
    c.set(24, 37, wh[5])
    c.set(24, 38, wh[1])
    # Shaft & vertical arm
    c.set(25, 37, wh[5])
    c.set(26, 37, wh[4])
    c.set(27, 37, wh[3])
    for cy_arm in range(32, 37):
        c.set(27, cy_arm, wh[5] if cy_arm < 35 else wh[4])
    # White handle grip knob at top-right
    c.set(28, 31, wh[6])
    c.set(29, 31, wh[6])
    c.set(28, 32, wh[4])
    c.set(29, 32, wh[3])

    # 4. Foreshortened Black Record on turntable top plane (cx=13.5, cy=29.0, rx=7.2, ry=3.1)
    rec_pts = c.ellipse_points(13.5, 29.0, 7.2, 3.1)
    rec_border = c.region_border(rec_pts)
    for x, y in rec_pts:
        dx = x - 13.5
        dy = (y - 29.0) * 2.2
        dist = math.hypot(dx, dy)
        if (x, y) in rec_border:
            c.set(x, y, ku[0])
        elif dist <= 1.9:
            # Festive red center record label + gold spindle dot
            c.set(x, y, rd[4] if dx <= 0 else rd[2])
        else:
            # Diagonal vinyl specular sheen wedges across top-left and bottom-right
            ang = math.degrees(math.atan2(dy, dx))
            if -155 <= ang <= -110 or 25 <= ang <= 70:
                c.set(x, y, ku[5] if -140 <= ang <= -120 else ku[3])
            elif int(round(dist)) == 4:
                c.set(x, y, ku[0])  # vinyl groove ring
            else:
                c.set(x, y, ku[1])
    c.set(14, 29, yl[5])  # brass center spindle

    # 5. Rear tonearm bracket + silver tonearm resting needle on black record
    c.rect(7, 23, 10, 25, st[0])
    c.set(8, 24, st[5])
    c.set(9, 24, st[3])
    tonearm = [(10, 24), (12, 24), (14, 24), (16, 25), (18, 26), (19, 27), (18, 28)]
    for i, (tx, ty) in enumerate(tonearm):
        c.set(tx, ty, st[5] if i < 4 else st[6])
        if c.get(tx, ty + 1) not in rec_pts and ty + 1 < 26:
            c.set(tx, ty + 1, st[0])
    # Soundbox head resting on right side of black record
    c.set(18, 28, st[6])
    c.set(19, 28, st[2])

    # 6. Fluted Blue Ice Horn opening diagonally upward over the black record
    # Curved 3D tube sweeping from rear bracket (8.5, 22.5) up-left through (5.5, 16.0)
    # and flaring wide diagonally up-right into a 7-fluted scalloped bell mouth centered at (18.5, 11.0).
    horn_tube = set()
    samples = 70
    # Bell ellipse basis vectors: tilted major axis u=(0.56, 0.83), minor axis v=(0.83, -0.56)
    ux, uy = 0.56, 0.83
    vx, vy = 0.83, -0.56

    def eval_bell(px, py):
        dx = px - 18.5
        dy = py - 11.0
        du = dx * ux + dy * uy
        dv = dx * vx + dy * vy
        theta = math.atan2(dv / 5.4, du / 9.2)
        # 7 scalloped ice petals around the bell lip
        scallop = 1.0 + 0.085 * math.cos(7.0 * theta)
        r_norm = math.hypot(du / 9.2, dv / 5.4) / scallop
        return r_norm, theta, du, dv

    # Build exterior horn neck & flared body connecting smoothly to bell ellipse
    p0 = (8.5, 22.5)
    p1 = (3.8, 16.5)
    p2 = (7.5, 9.2)
    p3 = (18.5, 11.0)
    for i in range(samples + 1):
        t = i / samples
        mt = 1.0 - t
        cx = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        cy = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        ru = 1.5 + 7.7 * (t ** 1.85)
        rv = 1.5 + 3.9 * (t ** 1.85)
        for y in range(2, 25):
            for x in range(2, 30):
                dx = x - cx
                dy = y - cy
                du = dx * ux + dy * uy
                dv = dx * vx + dy * vy
                ang = math.atan2(dv / rv, du / ru)
                flute_mod = 1.0 + (0.085 * (t ** 1.5)) * math.cos(7.0 * ang)
                if math.hypot(du / ru, dv / rv) <= flute_mod:
                    horn_tube.add((x, y))

    bell_mouth = set()
    for y in range(2, 22):
        for x in range(9, 30):
            r_norm, _, _, _ = eval_bell(x, y)
            if r_norm <= 1.0:
                bell_mouth.add((x, y))

    horn_all = horn_tube | bell_mouth
    horn_border = c.region_border(horn_all)

    # Shade exterior fluted blue ice body first
    for x, y in horn_all:
        if (x, y) in horn_border:
            c.set(x, y, gl[0] if (x + y) % 2 == 0 else bl[0])
            continue
        # Longitudinal flutes curving from neck (8.5, 22.5) toward bell
        ang_from_pivot = math.atan2(y - 19.5, x - 12.0)
        flute_wave = math.sin(ang_from_pivot * 9.0)
        # Top-left exterior catches bright winter light; lower/right neck shaded deep ice blue
        top_lit = (x - 0.8 * y)
        if y <= 11 and x <= 16:
            col = gl[6] if flute_wave > 0.35 else (gl[5] if flute_wave > -0.3 else bl[4])
        elif y <= 16 and x <= 11:
            col = gl[5] if flute_wave > 0.3 else (bl[4] if flute_wave > -0.3 else bl[3])
        elif y >= 18:
            col = bl[3] if flute_wave > 0.3 else (bl[2] if flute_wave > -0.2 else bl[1])
        else:
            col = gl[4] if (flute_wave > 0.25 and top_lit < 5) else bl[3]
        c.set(x, y, col)

    # Shade interior of diagonally-upward fluted bell mouth
    throat_x, throat_y = 14.2, 12.6
    bell_border = c.region_border(bell_mouth)
    for x, y in bell_mouth:
        r_norm, _, _, _ = eval_bell(x, y)
        if (x, y) in horn_border:
            # Outer lip against sky: dark ice-blue contour on shaded edge, crisp frost along upper-left
            c.set(x, y, bl[0] if y > 8 or x > 21 else gl[1])
            continue
        if (x, y) in bell_border:
            # Inner/front scalloped rim crossing over the horn body: gleaming frost-ice highlight!
            c.set(x, y, cw[5] if (x + y) % 3 != 0 else gl[6])
            continue

        # Radial fluted petal ridges radiating from deep throat (14.2, 12.6) to scalloped rim
        dx = x - throat_x
        dy = y - throat_y
        d_throat = math.hypot(dx, dy)
        petal_ang = math.atan2(dy, dx)
        rib = math.cos(7.0 * petal_ang)

        if d_throat <= 1.8:
            c.set(x, y, gl[0] if d_throat < 1.1 else bl[1])
        elif d_throat <= 3.6:
            c.set(x, y, bl[2] if rib > 0.2 else gl[1])
        else:
            # Top-left light enters the upward-tilted mouth, illuminating the lower-right inner petals
            lit_wall = (dx * 0.6 + dy * 0.5) > 0.5
            if r_norm > 0.84:
                c.set(x, y, gl[6] if (lit_wall or rib > 0.3) else gl[5])
            elif lit_wall:
                if rib > 0.35:
                    c.set(x, y, gl[6])
                elif rib > -0.2:
                    c.set(x, y, gl[5])
                else:
                    c.set(x, y, bl[4])
            else:
                # Upper-left inner overhang of bell mouth in cool translucent shade
                if rib > 0.35:
                    c.set(x, y, gl[4])
                elif rib > -0.2:
                    c.set(x, y, bl[3])
                else:
                    c.set(x, y, bl[2])

    # Crisp crystalline specular ice sparkles on upper-left outer bend & lower-right fluted lip
    for sx, sy in ((6, 13), (7, 11), (10, 7), (15, 3), (25, 14)):
        if (sx, sy) in horn_all and (sx, sy) not in horn_border:
            c.set(sx, sy, cw[5])

    # Brass/steel collar ring joining ice horn neck to rear tonearm bracket
    c.hline(7, 10, 22, st[0])
    c.set(8, 22, st[5])
    c.set(9, 22, st[4])

    return c.img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(16)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-wicker-pram", 48, 32, draw_snowbound_wicker_pram()),
        ("fa-mitten-backed-settee", 48, 32, draw_mitten_backed_settee()),
        ("fa-ice-festival-gramophone", 32, 48, draw_ice_festival_gramophone()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()