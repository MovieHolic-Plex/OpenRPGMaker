import sys
import os
import math
import random
import pathlib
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, col)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)

    def ellipse(self, x1, y1, x2, y2, fill=None, outline=None):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                cx = (x1 + x2) / 2.0
                cy = (y1 + y2) / 2.0
                rx = (x2 - x1 + 1) / 2.0
                ry = (y2 - y1 + 1) / 2.0
                if rx <= 0 or ry <= 0:
                    continue
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    if fill is not None:
                        self.set_px(x, y, fill)
        if outline is not None:
            for y in range(y1, y2 + 1):
                for x in range(x1, x2 + 1):
                    if self.get_px(x, y)[3] == 255:
                        # Check 4-neighbors outside ellipse
                        cx = (x1 + x2) / 2.0
                        cy = (y1 + y2) / 2.0
                        rx = (x2 - x1 + 1) / 2.0
                        ry = (y2 - y1 + 1) / 2.0
                        edge = False
                        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                            nx, ny = x + dx, y + dy
                            if (((nx - cx) / rx) ** 2 + ((ny - cy) / ry) ** 2) > 1.0:
                                edge = True
                                break
                        if edge:
                            self.set_px(x, y, outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_pinecone(c, cx, cy, rx, ry, ramp, tilt=0):
    """Draws a crisp pixel-art russet pinecone with scaled texture and outline."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            # Slightly egg/cone shaped (narrower at top)
            t = (dy + ry) / max(1.0, (2.0 * ry))  # 0 at top, 1 at bottom
            w_scale = 0.65 + 0.45 * math.sin(t * math.pi * 0.85)
            adj_dx = dx - tilt * (0.5 - t)
            nx = adj_dx / max(0.8, rx * w_scale)
            ny = dy / max(0.8, ry)
            dist = nx * nx + ny * ny
            if dist <= 1.0:
                px_x = int(round(cx + dx))
                px_y = int(round(cy + dy))
                # Check if border
                is_edge = dist > 0.66 or abs(dy) == ry
                if is_edge:
                    c.set_px(px_x, px_y, ramp[0])
                else:
                    # Scale pattern + top-left lighting
                    light = -nx * 0.6 - ny * 0.5
                    scale_pat = ((px_x + px_y) % 2 == 0)
                    row_ridge = (dy % 2 == 0)
                    if light > 0.25 and scale_pat:
                        col = ramp[5]
                    elif light > -0.05:
                        col = ramp[4] if scale_pat else ramp[3]
                    elif light > -0.35:
                        col = ramp[3] if row_ridge else ramp[2]
                    else:
                        col = ramp[1]
                    c.set_px(px_x, px_y, col)
    # Crisp scale highlights on upper-left side
    c.set_px(cx - max(1, rx // 3), cy - max(1, ry // 3), ramp[5])
    if rx >= 4 and ry >= 4:
        c.set_px(cx, cy - ry + 1, ramp[4])
        c.set_px(cx - 1, cy, ramp[4])
        c.set_px(cx + 1, cy - 1, ramp[4])
        c.set_px(cx - 1, cy + 1, ramp[3])
        c.set_px(cx + 1, cy + 1, ramp[2])


def build_pinecone_kindling():
    """
    fa-lodge-pinecone-kindling (32x32):
    An open birch-bark carrier bulges with russet pinecones,
    its tall bentwood handle framing the two largest cones above the rim.
    """
    c = Canvas(32, 32)
    kin = PAL["kinari"]     # Birch bark exterior (creamy white/warm gray-pink)
    crm = PAL["cream"]      # Birch bark warm highlights / inner curl
    cha = PAL["cha"]        # Bentwood handle & leather/bark stitching
    wd = PAL["wood"]        # Bentwood handle & dark bark lenticels
    brk = PAL["brick"]      # Russet pinecones
    flw = PAL["floorwood"]  # Warm russet/amber pinecone accents
    ink = PAL["ink"]        # Ground contact shadow
    pav = PAL["pavement"]   # Soft shadow edge

    # 1. Soft opaque contact shadow on ground (y=27..30)
    c.ellipse(5, 27, 26, 30, fill=pav[0])
    c.ellipse(7, 27, 24, 29, fill=ink[1])

    # 2. Back arch segment of tall bentwood handle (behind back cones if needed, or framing them)
    # The handle arches from left side (x=6, y=17) up to top (x=13..18, y=2..3) down to right side (x=25, y=17)
    handle_pts = []
    for x in range(5, 27):
        norm = (x - 15.5) / 10.5
        if abs(norm) <= 1.0:
            y_top = int(round(2 + 13 * (norm ** 2)))
            handle_pts.append((x, y_top))

    # Draw back rim of birch-bark carrier (3/4 view open oval y=12..19, x=4..27)
    c.ellipse(4, 12, 27, 20, fill=wd[2], outline=kin[0])
    c.ellipse(5, 13, 26, 19, fill=wd[1])

    # 3. Heap of smaller russet pinecones filling the carrier opening (back/side layers)
    draw_pinecone(c, 8, 15, 3, 3, brk, tilt=-1)
    draw_pinecone(c, 23, 15, 3, 3, brk, tilt=1)
    draw_pinecone(c, 15, 13, 4, 3, cha, tilt=0)
    # Kindling twigs peeking out left & right
    c.hline(3, 6, 15, wd[0])
    c.hline(4, 7, 14, wd[4])
    c.set_px(3, 14, wd[5])
    c.hline(25, 28, 16, wd[0])
    c.hline(24, 27, 15, wd[3])
    c.set_px(28, 15, wd[4])

    # 4. Two LARGEST russet pinecones bulging prominently above the rim, framed by the tall handle!
    # Left large russet cone (centered around x=12, y=12, rising up to y=6)
    draw_pinecone(c, 12, 12, 4, 6, brk, tilt=-1)
    # Extra russet scale detail on large cone 1
    c.set_px(11, 8, brk[6])
    c.set_px(10, 10, brk[6])
    c.set_px(12, 10, brk[5])
    c.set_px(11, 12, brk[5])
    c.set_px(13, 12, brk[4])
    c.set_px(10, 14, brk[4])
    c.set_px(12, 14, brk[3])
    c.set_px(14, 11, brk[2])
    c.set_px(14, 13, brk[1])

    # Right large russet cone (centered around x=19, y=12, rising up to y=6)
    draw_pinecone(c, 19, 12, 4, 6, brk, tilt=1)
    # Extra warm russet scale detail on large cone 2
    c.set_px(18, 8, brk[6])
    c.set_px(17, 10, brk[5])
    c.set_px(19, 10, flw[4])
    c.set_px(18, 12, brk[5])
    c.set_px(20, 12, brk[4])
    c.set_px(17, 14, brk[4])
    c.set_px(19, 14, brk[3])
    c.set_px(21, 11, brk[2])
    c.set_px(21, 13, brk[1])

    # Lower front cluster of pinecones bulging over front rim (y=15..19)
    draw_pinecone(c, 9, 17, 3, 3, cha, tilt=-1)
    draw_pinecone(c, 15, 17, 4, 3, brk, tilt=0)
    c.set_px(14, 16, brk[5])
    c.set_px(16, 16, brk[4])
    draw_pinecone(c, 22, 17, 3, 3, brk, tilt=1)

    # 5. Tall bentwood handle framing the two largest cones above the rim
    # Arch spans x=5..26, top at y=2..4 (framing cones which sit at x=8..23, y=6..18)
    # Draw handle band (3px thick wood band with darkwood/wood[0] outline)
    for x in range(5, 27):
        norm = (x - 15.5) / 10.5
        y_mid = int(round(3.0 + 13.5 * (norm ** 2)))
        # Outer and inner wood outline
        c.set_px(x, y_mid - 2, wd[0])
        c.set_px(x, y_mid + 1, wd[0])
        # Fill wood thickness
        if x < 16:
            c.set_px(x, y_mid - 1, wd[6] if x > 9 else wd[5])
            c.set_px(x, y_mid, wd[4])
        else:
            c.set_px(x, y_mid - 1, wd[5] if x < 21 else wd[3])
            c.set_px(x, y_mid, wd[2])

    # Clean vertical-ish handle side straps descending to attach onto front/side of carrier
    for y in range(14, 23):
        # Left strap at x=5..7
        c.set_px(4, y, wd[0])
        c.set_px(5, y, wd[5])
        c.set_px(6, y, wd[3])
        c.set_px(7, y, wd[0])
        # Right strap at x=24..27
        c.set_px(24, y, wd[0])
        c.set_px(25, y, wd[4])
        c.set_px(26, y, wd[2])
        c.set_px(27, y, wd[0])

    # 6. Front body of open birch-bark carrier (y=17..28, x=4..27)
    # Curved trough/basket front face in 3/4 view
    for y in range(17, 29):
        # Taper slightly inward toward bottom
        dy = y - 17
        inset = 0 if dy < 5 else (1 if dy < 8 else (2 if dy < 10 else 4))
        x_left = 4 + inset
        x_right = 27 - inset
        # Curved front rim dip: top of front wall is at y=18 on sides, y=20 in center
        for x in range(x_left, x_right + 1):
            rim_y = 18 + int(round(1.6 * math.cos(((x - 15.5) / 12.0) * (math.pi / 2))))
            if y < rim_y:
                continue
            # Outlines
            if x == x_left or x == x_right or y == 28 or (y == 27 and (x <= x_left + 1 or x >= x_right - 1)):
                c.set_px(x, y, kin[0])
            elif y == rim_y:
                # Rolled birch-bark top rim with warm inner bark edge
                c.set_px(x, y, cha[2] if x > 18 else cha[4])
            elif y == rim_y + 1:
                # Bright rolled rim highlight
                c.set_px(x, y, crm[6] if x < 17 else crm[4])
            else:
                # Birch bark cylinder shading (light from top-left)
                nx = (x - 15.5) / 11.5
                if nx < -0.45:
                    col = kin[4]
                elif nx < 0.05:
                    col = kin[5]
                elif nx < 0.45:
                    col = kin[3]
                elif nx < 0.75:
                    col = kin[2]
                else:
                    col = kin[1]
                # Bottom curvature shading
                if y >= 26:
                    col = kin[2] if nx < 0.1 else kin[1]
                c.set_px(x, y, col)

    # Birch-bark characteristic horizontal dark lenticels (striations) & folded corner lacing
    lenticels = [
        (8, 22, 11, kin[1]),
        (9, 22, 10, wd[2]),
        (13, 24, 16, kin[1]),
        (14, 24, 15, wd[2]),
        (18, 22, 21, kin[0]),
        (10, 26, 12, kin[1]),
        (20, 25, 22, kin[0]),
    ]
    for x1, ly, x2, lcol in lenticels:
        c.hline(x1, x2, ly, lcol)

    # Folded birch bark seam & spruce-root X-stitches on left & right front corners
    for sy in [21, 24]:
        c.set_px(7, sy, wd[2])
        c.set_px(8, sy + 1, wd[1])
        c.set_px(24, sy, wd[1])
        c.set_px(23, sy + 1, wd[0])

    # Re-stamp handle side attachment brackets/pegs on front-sides of carrier (x=5..6, x=25..26, y=18..23)
    for y in range(18, 23):
        c.set_px(5, y, wd[4])
        c.set_px(6, y, wd[2])
        c.set_px(7, y, wd[0])
        c.set_px(24, y, wd[0])
        c.set_px(25, y, wd[3])
        c.set_px(26, y, wd[1])
    # Wooden rivet pegs on handle joints
    c.set_px(5, 21, crm[5])
    c.set_px(25, 21, crm[3])
    c.hline(5, 6, 23, wd[0])
    c.hline(25, 26, 23, wd[0])

    return c.img


def build_hooded_chair():
    """
    fa-lodge-hooded-chair (32x48):
    A woven rush fireside chair curves into a deep hood over its red seat pad,
    with stout wooden legs visible beneath the skirt.
    Strict 3/4 top-down view: Chair angled/facing forward in 3/4 top-down so top of curved hood dome,
    deep hooded interior, generous red seat pad top plane, woven rush armrests & skirt,
    and stout wooden legs beneath the skirt all read clearly!
    """
    c = Canvas(32, 48)
    strw = PAL["straw"]     # Woven rush main golden-straw ramp
    ced = PAL["cedar"]      # Warm woven rush shadows / braided trim
    wd = PAL["wood"]        # Stout wooden legs & dark rush crevices
    dwd = PAL["darkwood"]   # Deep interior hood shadow & leg outlines
    red = PAL["red"]        # Red seat pad
    aka = PAL["aka"]        # Warm cushion highlights/piping
    ink = PAL["ink"]        # Ground contact shadow
    pav = PAL["pavement"]   # Soft contact shadow outer ring

    # 1. Ground contact shadow under legs & skirt (y=41..46)
    c.ellipse(4, 41, 27, 46, fill=pav[0])
    c.ellipse(6, 42, 25, 45, fill=ink[1])

    # 2. Stout wooden legs visible beneath the woven skirt (front-left, front-right, and back legs peeking at sides)
    # Back-left leg (slightly higher & tucked behind skirt outer corner, x=5..7, y=38..42)
    c.rect(4, 37, 7, 42, fill=wd[2], outline=dwd[0])
    c.vline(5, 38, 41, wd[3])

    # Back-right leg (x=24..27, y=37..42)
    c.rect(24, 37, 27, 42, fill=wd[1], outline=dwd[0])
    c.vline(25, 38, 41, wd[2])

    # Front-left stout wooden leg (x=6..10, y=39..45)
    c.rect(6, 39, 10, 45, fill=wd[4], outline=dwd[0])
    c.vline(7, 40, 44, wd[6])   # Bright left highlight
    c.vline(8, 40, 44, wd[4])
    c.vline(9, 40, 44, wd[2])
    c.hline(7, 9, 40, wd[2])    # Under-skirt shadow on leg top

    # Front-right stout wooden leg (x=21..25, y=39..45)
    c.rect(21, 39, 25, 45, fill=wd[3], outline=dwd[0])
    c.vline(22, 40, 44, wd[5])
    c.vline(23, 40, 44, wd[3])
    c.vline(24, 40, 44, wd[1])
    c.hline(22, 24, 40, wd[1])

    # 3. Chair outer hooded shell & woven rush body
    # Top dome of the curved hood seen from 3/4 top-down (y=2..16, x=4..27)
    # Outer silhouette spans y=2..40, x=3..28
    for y in range(2, 41):
        if y < 10:
            # Dome curves out from x=9..22 at y=2 to x=4..27 at y=9
            t = (y - 2) / 8.0
            half_w = int(round(6.5 + 6.0 * math.sin(t * math.pi * 0.5)))
        elif y < 28:
            # Main hooded wingback sides flare slightly at armrests (y=20..27 -> half_w=13)
            half_w = 12 if y < 18 else 13
        else:
            # Lower chair body & woven rush skirt (y=28..40 -> half_w=12, bottom=11)
            half_w = 12 if y < 39 else 11

        x1 = 15 - half_w
        x2 = 16 + half_w

        for x in range(x1, x2 + 1):
            is_border = (x == x1 or x == x2 or y == 2 or y == 40)
            if y == 3 and (x <= x1 + 1 or x >= x2 - 1):
                is_border = True
            if is_border:
                c.set_px(x, y, strw[0])
            else:
                # Top-down hood dome plane (y=3..11) receives strong top-left light!
                nx = (x - 15.5) / 13.0
                if y <= 11:
                    ny = (y - 7.0) / 5.0
                    weave = ((x + y) % 2 == 0)
                    if nx < -0.2 and ny < 0.2:
                        col = strw[5] if weave else strw[4]
                    elif nx < 0.35:
                        col = strw[4] if weave else strw[3]
                    else:
                        col = strw[3] if weave else strw[2]
                else:
                    # Outer rush sides & front skirt
                    weave = ((x // 2 + y) % 2 == 0)
                    if nx < -0.4:
                        col = strw[4] if weave else strw[3]
                    elif nx < 0.2:
                        col = strw[3] if weave else strw[2]
                    else:
                        col = strw[2] if weave else strw[1]
                c.set_px(x, y, col)

    # 4. Deep curved hood alcove interior (y=9..27, x=6..25)
    # In 3/4 top-down view, we see the top outer roof of the hood (y=2..9) AND look down/into
    # the deep recessed canopy over the seat!
    for y in range(9, 28):
        if y < 14:
            # Arch opening under front lip of hood
            t = (y - 9) / 5.0
            hw = int(round(5.0 + 4.5 * math.sin(t * math.pi * 0.5)))
        else:
            hw = 9
        ix1 = 15 - hw
        ix2 = 16 + hw
        for x in range(ix1, ix2 + 1):
            # Deep concave shadow inside hood: darkest under top canopy, warmer woven rush lower down
            depth_y = (y - 9) / 18.0
            nx = (x - 15.5) / 9.5
            weave = ((x + y * 2) % 3 == 0)
            if y <= 12:
                col = wd[1] if not weave else wd[2]
            elif y <= 16:
                # Left inner wall catches shadowy bounce, right inner wall is deeper in shadow
                if nx > 0.2:
                    col = ced[1] if weave else wd[2]
                else:
                    col = wd[2] if weave else wd[1]
            else:
                # Backrest woven rush curved wall behind red seat pad
                if nx > 0.15:
                    col = strw[2] if weave else ced[2]
                elif nx > -0.35:
                    col = strw[1] if weave else ced[1]
                else:
                    col = ced[1] if weave else wd[2]
            c.set_px(x, y, col)

    # Braided rush front arch rim of the hood (framing the opening cleanly!)
    for y in range(8, 26):
        if y < 14:
            t = max(0.0, (y - 8) / 6.0)
            hw = int(round(5.0 + 5.0 * math.sin(t * math.pi * 0.5)))
            lx, rx = 15 - hw, 16 + hw
            # Thick braided rope trim along hood arch
            c.set_px(lx, y, strw[5] if (y % 2 == 0) else strw[4])
            c.set_px(lx + 1, y, strw[0])
            c.set_px(rx, y, strw[3] if (y % 2 == 0) else strw[2])
            c.set_px(rx - 1, y, strw[0])
            if y <= 10:
                for bx in range(lx + 1, rx):
                    c.set_px(bx, y, strw[5] if (bx % 2 == 0) else strw[4])
                    c.set_px(bx, y + 1, strw[0])
        else:
            # Vertical braided rush trim transitioning into rolled armrests
            c.set_px(5, y, strw[5] if (y % 2 == 0) else strw[4])
            c.set_px(6, y, strw[0])
            c.set_px(26, y, strw[3] if (y % 2 == 0) else strw[2])
            c.set_px(25, y, strw[0])

    # Curved ribs on top of woven rush hood dome to reinforce 3/4 top-down curvature
    for rib_x in [10, 15, 21]:
        for ry in range(3, 8):
            dx = -1 if (rib_x < 15 and ry > 5) else (1 if (rib_x > 16 and ry > 5) else 0)
            c.set_px(rib_x + dx, ry, strw[2] if rib_x > 16 else strw[3])

    # 5. Prominent RED SEAT PAD (y=22..32, x=6..25)
    # Shows broad 3/4 top plane (y=22..29) and plump front cushion thickness (y=29..32)
    # Outline seat pad in red[0]
    c.rect(6, 23, 25, 32, fill=red[3], outline=red[0])
    # Round corners slightly
    c.hline(7, 24, 22, red[0])
    c.hline(7, 24, 23, red[3])

    # Top plane of red cushion (y=23..28) lit from top-left, shadowed under hood at very back (y=23..24)
    for y in range(23, 29):
        for x in range(7, 25):
            if y == 23:
                col = red[1] if x < 16 else red[1]  # Tucked under hood backrest
            elif y == 24:
                col = red[2] if x < 18 else red[1]
            else:
                # Plump top cushion surface
                if x < 15 and y < 28:
                    col = red[4]
                elif x < 20:
                    col = red[3]
                else:
                    col = red[2]
            c.set_px(x, y, col)

    # Tufted button dimples & bright highlight on top-left of red cushion
    c.hline(9, 14, 26, red[5])
    c.set_px(12, 25, red[2])  # Left button tuft
    c.set_px(12, 26, red[4])
    c.set_px(19, 25, red[1])  # Right button tuft
    c.set_px(19, 26, red[3])

    # Piping seam between top plane and front vertical edge of cushion (y=29)
    for x in range(7, 25):
        c.set_px(x, 29, red[5] if x < 16 else red[4])

    # Front thickness face of red seat pad (y=30..31)
    for x in range(7, 25):
        c.set_px(x, 30, red[3] if x < 15 else red[2])
        c.set_px(x, 31, red[1])
    c.hline(7, 24, 32, red[0])

    # 6. Rolled woven rush armrests flanking the red seat pad (x=3..7 and x=24..28, y=21..32)
    # Left armrest (shows top plane y=21..25 and front roll face y=26..31)
    c.rect(3, 21, 7, 31, fill=strw[4], outline=strw[0])
    for y in range(22, 27):
        c.set_px(4, y, strw[5] if y % 2 == 0 else strw[4])
        c.set_px(5, y, strw[4] if y % 2 == 0 else strw[3])
        c.set_px(6, y, strw[3])
    # Front roll of left armrest
    c.rect(3, 27, 7, 31, fill=strw[3], outline=strw[0])
    c.set_px(4, 28, strw[5])
    c.set_px(5, 28, strw[4])
    c.set_px(4, 29, strw[4])
    c.set_px(5, 29, strw[3])
    c.set_px(6, 29, strw[2])
    c.set_px(5, 30, strw[2])

    # Right armrest (x=24..28, y=21..31)
    c.rect(24, 21, 28, 31, fill=strw[2], outline=strw[0])
    for y in range(22, 27):
        c.set_px(25, y, strw[4] if y % 2 == 0 else strw[3])
        c.set_px(26, y, strw[3] if y % 2 == 0 else strw[2])
        c.set_px(27, y, strw[1])
    # Front roll of right armrest
    c.rect(24, 27, 28, 31, fill=strw[2], outline=strw[0])
    c.set_px(25, 28, strw[4])
    c.set_px(26, 28, strw[3])
    c.set_px(25, 29, strw[3])
    c.set_px(26, 29, strw[2])
    c.set_px(27, 29, strw[1])

    # 7. Woven rush front skirt below seat pad (y=33..40, x=4..27)
    # Horizontal braided band at y=33..34, vertical/herringbone rush skirt y=35..39, braided hem at y=39..40
    c.hline(4, 27, 33, strw[0])
    for x in range(5, 27):
        # Braided rail right under cushion
        if x < 16:
            c.set_px(x, 34, strw[4] if x % 2 == 0 else strw[3])
        else:
            c.set_px(x, 34, strw[3] if x % 2 == 0 else strw[2])
        c.set_px(x, 35, ced[1] if x % 2 == 0 else strw[1])

    # Skirt woven vertical bundles (y=36..39)
    for y in range(36, 40):
        for x in range(5, 27):
            bundle = (x % 2 == 0)
            alt = ((x + y) % 2 == 0)
            if x < 11:
                col = strw[4] if (bundle and alt) else (strw[3] if bundle else strw[2])
            elif x < 20:
                col = strw[3] if (bundle and alt) else (strw[2] if bundle else ced[2])
            else:
                col = strw[2] if bundle else strw[1]
            c.set_px(x, y, col)

    # Crisp bottom skirt outline at y=40 (arches slightly up by 1px in center or straight braided trim so stout legs peek cleanly below!)
    for x in range(5, 27):
        c.set_px(x, 39, strw[4] if (x < 16 and x % 2 == 0) else (strw[2] if x % 2 == 0 else strw[1]))
        c.set_px(x, 40, strw[0])
    c.set_px(4, 40, (0, 0, 0, 0))
    c.set_px(27, 40, (0, 0, 0, 0))
    c.set_px(5, 40, strw[0])
    c.set_px(26, 40, strw[0])

    return c.img


def build_blanket_poncho():
    """
    fa-lodge-blanket-poncho (32x32):
    A forest-green wool poncho lies spread in a broad diamond with a dark neck slit,
    a folded hood and short cream fringe along the near point.
    Strict 3/4 top-down perspective: NOT a rigid 2:1 isometric tile, instead a soft, thick
    draped wool garment spread in a broad foreshortened 3/4 diamond on the floor (top plane
    clearly visible with raised 3D folded hood volume, soft wool thickness/folds at front edges,
    woven lodge border stripe, dark neck slit, and short cream fringe hanging from the near front point).
    """
    c = Canvas(32, 32)
    fol = PAL["foliage"]    # Forest-green wool ramp (rich deep forest greens)
    grn = PAL["green"]      # Pine/forest green cool midtones
    mid = PAL["midori"]     # Muted wool highlights/weave texture
    crm = PAL["cream"]      # Short cream fringe & woven lodge stripe accent
    cha = PAL["cha"]        # Warm leather/wood toggle or dark trim shadow
    ink = PAL["ink"]        # Dark neck slit interior & contact shadow
    pav = PAL["pavement"]   # Soft contact shadow under fringe/edges

    # 1. Ground contact shadow beneath the broad spread poncho & fringe (y=16..30)
    for y in range(15, 30):
        # Broad rounded diamond shadow offset 1px down-right
        cy = 16.5
        if y <= 16:
            hw = int(round(14.0 * (1.0 - (16.5 - y) / 9.5)))
        else:
            hw = int(round(14.0 * (1.0 - (y - 16.5) / 13.5)))
        if hw > 0:
            c.hline(16 - hw, 16 + hw, y + 1, pav[0])

    # 2. Broad 3/4 foreshortened wool diamond body
    # Top point around (15..16, 4), Left point (1..2, 15), Right point (29..30, 15), Near point (15..16, 26)
    # Notice slightly curved organic wool drape edges so it looks like thick soft fabric, not a flat geometric tile,
    # plus a visible 2px wool front edge thickness along the two near sides!
    def diamond_bounds(y):
        if y < 4 or y > 26:
            return None
        if y <= 15:
            # Upper half (foreshortened in 3/4 view: 11px tall from y=4 to y=15, expanding to full 30px width!)
            t = (y - 4) / 11.0
            # Soft convex wool curve
            curve = math.pow(t, 0.88)
            hw = int(round(1.0 + 13.0 * curve))
        else:
            # Lower/near half (y=15 to y=26: 11px tall, tapering to near point at y=26)
            t = (26 - y) / 11.0
            curve = math.pow(t, 0.92)
            hw = int(round(1.0 + 13.0 * curve))
        return (15 - hw, 16 + hw)

    # Draw thick wool underside/front lip first (shifted +1px in y for 3D blanket thickness on near edges)
    for y in range(15, 27):
        b = diamond_bounds(y)
        if b:
            x1, x2 = b
            c.hline(x1, x2, y + 1, fol[0])
            if x2 - x1 >= 4:
                for x in range(x1 + 1, x2):
                    c.set_px(x, y, fol[1] if x > 15 else fol[2])

    # Draw main forest-green wool top surface
    for y in range(4, 27):
        b = diamond_bounds(y)
        if not b:
            continue
        x1, x2 = b
        for x in range(x1, x2 + 1):
            # Check perimeter outline
            b_prev = diamond_bounds(y - 1)
            b_next = diamond_bounds(y + 1)
            is_top_out = (b_prev is None) or (x < b_prev[0] or x > b_prev[1])
            is_bot_out = (b_next is None) or (x < b_next[0] or x > b_next[1])
            if x == x1 or x == x2 or is_top_out:
                c.set_px(x, y, fol[0])
            elif is_bot_out:
                # Near front folded edge thickness highlight/midtone above dark bottom outline
                c.set_px(x, y, fol[2] if x <= 15 else fol[1])
            else:
                # Top-left directional lighting + soft radiating wool drape folds + twill texture
                dx = x - 15.5
                dy = y - 15.0
                # Soft ripple folds radiating from neck/shoulders toward left & right wings
                fold = math.sin(dx * 0.42 + dy * 0.25)
                twill = ((x + y) % 2 == 0)
                light = (-dx / 15.0) * 0.55 + (-dy / 12.0) * 0.45 + fold * 0.22

                if light > 0.35:
                    col = fol[4] if twill else grn[3]
                elif light > 0.05:
                    col = grn[2] if twill else fol[3]
                elif light > -0.25:
                    col = fol[2] if twill else grn[1]
                else:
                    col = fol[1] if twill else grn[0]
                c.set_px(x, y, col)

    # 3. Classic lodge blanket inset border stripe parallel to the near diamond edges
    # Subtle cream & deep-green woven border inset ~3px from the near edges
    for y in range(13, 24):
        b = diamond_bounds(y + 3)
        if b:
            sx1, sx2 = b[0] + 1, b[1] - 1
            if sx1 <= 15 and y >= 14:
                c.set_px(sx1, y, crm[4] if (y % 2 == 0) else crm[3])
                c.set_px(sx1 + 1, y, fol[1])
            if sx2 >= 16 and y >= 14:
                c.set_px(sx2, y, crm[3] if (y % 2 == 0) else crm[2])
                c.set_px(sx2 - 1, y, fol[1])

    # 4. Short CREAM FRINGE along the near point (hanging vertically/3-4 downward from near edges y=21..27)
    # "short cream fringe along the near point" — concentrated around the front V-point (x=8..23, y=22..30)
    for x in range(8, 24):
        # Find bottom edge of poncho at this x
        bot_y = None
        for y in range(27, 15, -1):
            b = diamond_bounds(y)
            if b and b[0] <= x <= b[1]:
                bot_y = y + 1
                break
        if bot_y is not None and bot_y >= 22:
            # Short 3px cream fringe tassels hanging from the near point edge
            is_tassel = (x % 2 == 0) or (14 <= x <= 17)
            fringe_len = 3 if (13 <= x <= 18) else 2
            # Knot row at poncho hem
            c.set_px(x, bot_y, crm[1] if x > 16 else crm[2])
            for fy in range(1, fringe_len + 1):
                ty = bot_y + fy
                if ty >= 31:
                    break
                if is_tassel:
                    if fy == 1:
                        col = crm[5] if x <= 16 else crm[4]
                    elif fy == fringe_len:
                        col = crm[6] if (x <= 15 and x % 2 == 0) else crm[3]
                    else:
                        col = crm[4] if x <= 16 else crm[3]
                    c.set_px(x, ty, col)
                else:
                    # Darker recessed gap/shadow strand between cream tassels for unmistakable fringe readability
                    if fy < fringe_len:
                        c.set_px(x, ty, crm[0])

    # 5. Folded HOOD & DARK NECK SLIT (center-upper region, x=10..21, y=4..18)
    # In 3/4 top-down view:
    # - The folded hood rests piled & folded back behind/around the neck opening (y=3..13, x=10..21)
    #   with a clear 3D top fold plane, soft shadow crease under it, and side collar flaps.
    # - Below the hood edge sits the unmistakable DARK NECK SLIT (V-slit / keyhole opening at x=14..17, y=12..18).

    # Cast shadow under the thick folded hood onto the poncho shoulders (y=12..14, x=9..22)
    for x in range(10, 22):
        c.set_px(x, 12, fol[0])
        if 11 <= x <= 20:
            c.set_px(x, 13, fol[1])

    # Raised folded hood mass (y=3..12, x=10..21) — thick layered forest-green wool hood folded flat-back
    # Bottom layer of hood (collar base y=6..12, x=10..21)
    c.poly([(12, 4), (19, 4), (21, 9), (20, 12), (11, 12), (10, 9)], fill=fol[2], outline=fol[0])
    # Upper folded-over hood flap (y=3..10, x=11..20) showing thick 3D top plane
    c.poly([(13, 3), (18, 3), (20, 7), (19, 10), (12, 10), (11, 7)], fill=fol[3], outline=fol[0])

    # Shade folded hood with 3D top-left lighting & soft fold crease
    for y in range(4, 10):
        for x in range(12, 20):
            if c.get_px(x, y) != fol[0]:
                if y <= 6 and x <= 16:
                    c.set_px(x, y, fol[4] if (x + y) % 2 == 0 else mid[4])
                elif x <= 17 and y <= 8:
                    c.set_px(x, y, fol[3])
                else:
                    c.set_px(x, y, fol[2])

    # Hood fold crease line & front hood opening overlap around neck
    c.hline(12, 19, 9, fol[1])
    c.hline(13, 18, 10, fol[0])
    # Left & right hood lapel/collar folds framing top of neck slit (x=11..14 and x=17..20, y=10..14)
    c.poly([(10, 9), (14, 11), (14, 14), (11, 12)], fill=fol[3], outline=fol[0])
    c.set_px(12, 11, fol[4])
    c.set_px(13, 12, fol[3])

    c.poly([(21, 9), (17, 11), (17, 14), (20, 12)], fill=fol[2], outline=fol[0])
    c.set_px(19, 11, fol[2])
    c.set_px(18, 12, fol[1])

    # 6. Unmistakable DARK NECK SLIT (y=11..19, centered at x=15..16)
    # Wide dark collar opening at y=11..14 tapering into a crisp vertical front neck slit down to y=19
    # Collar trim / blanket stitch edge around neck slit
    for y in range(11, 20):
        if y <= 14:
            # Upper V-neck opening between hood lapels
            c.set_px(13, y, cha[1])
            c.set_px(14, y, ink[0])
            c.set_px(15, y, ink[0])
            c.set_px(16, y, ink[0])
            c.set_px(17, y, ink[0])
            c.set_px(18, y, fol[0])
        elif y <= 17:
            # Narrower vertical dark slit
            c.set_px(14, y, cha[1])
            c.set_px(15, y, ink[0])
            c.set_px(16, y, ink[0])
            c.set_px(17, y, fol[0])
        else:
            # Bottom tip of slit with small cream/leather reinforcement stitch at y=19
            c.set_px(15, y, ink[0])
            c.set_px(16, y, ink[1])
            c.set_px(14, y, fol[1])
            c.set_px(17, y, fol[0])

    # Small cream whip-stitch / bar-tack at bottom of dark neck slit & collar corners so slit pops clearly
    c.hline(15, 16, 20, crm[3])
    c.set_px(13, 15, crm[3])
    c.set_px(18, 15, crm[2])

    return c.img


def verify_sprite(img, sprite_id, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-pinecone-kindling", (32, 32), build_pinecone_kindling()),
        ("fa-lodge-hooded-chair", (32, 48), build_hooded_chair()),
        ("fa-lodge-blanket-poncho", (32, 32), build_blanket_poncho()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()