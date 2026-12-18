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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def is_border_4(pt, mask, w, h):
    x, y = pt
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_oval_shadow(img, ellipses, outer_col, inner_col):
    w, h = img.size
    mask = set()
    inner = set()
    for cx, cy, rx, ry in ellipses:
        for y in range(h):
            for x in range(w):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    mask.add((x, y))
                if d <= 0.48:
                    inner.add((x, y))
    for x, y in mask:
        put_px(img, x, y, inner_col if (x, y) in inner else outer_col)


# ---------------------------------------------------------------------------
# Sprite 1: fa-sun-dried-gourd-canteen (32x32)
# ---------------------------------------------------------------------------
def draw_single_gourd(img, cx, top_y, bot_y):
    w, h = img.size
    Y = RAMPS["yellow"]
    DW = RAMPS["darkwood"]
    WD = RAMPS["wood"]

    # Flattened gourd body scanlines (15px max width centered at cx)
    body_y0 = top_y + 5
    height = bot_y - body_y0
    body_mask = set()
    row_half_w = {}
    for y in range(body_y0, bot_y + 1):
        t = (y - body_y0) / float(height)
        if t < 0.08:
            hw = 3
        elif t < 0.16:
            hw = 5
        elif t < 0.36:
            hw = 6
        elif t < 0.44:
            hw = 6
        elif t < 0.80:
            hw = 7
        elif t < 0.89:
            hw = 6
        elif t < 0.95:
            hw = 5
        else:
            hw = 3
        row_half_w[y] = hw
        for x in range(cx - hw, cx + hw + 1):
            body_mask.add((x, y))

    for x, y in body_mask:
        if is_border_4((x, y), body_mask, w, h):
            put_px(img, x, y, Y[0])
            continue
        hw = max(1, row_half_w[y] - 1)
        u = (x - cx) / float(hw)
        v = (y - body_y0) / float(height)

        # 3/4 top shoulder plane (upper ~35% of gourd body)
        if v < 0.34:
            d_spec = ((x - (cx - 2.2)) / 2.3) ** 2 + ((y - (body_y0 + 2.3)) / 1.6) ** 2
            if d_spec <= 1.0:
                col = Y[5]
            elif u < 0.38:
                col = Y[4]
            elif u < 0.75:
                col = Y[3]
            else:
                col = Y[2]
        else:
            # Flattened front belly face with top-left light & subtle dried gourd rib
            if u > 0.72 or v > 0.88:
                col = Y[1]
            elif u > 0.32 or v > 0.78:
                col = Y[2]
            elif u < -0.68:
                col = Y[2]
            else:
                col = Y[3]
                if -0.55 <= u <= -0.15 and 0.34 <= v <= 0.70:
                    col = Y[4]
            # Subtle vertical dried-rind rib line
            if x == cx + 2 and 0.25 <= v <= 0.76:
                col = Y[2] if col == Y[3] else Y[1]
        put_px(img, x, y, col)

    # Short open neck in 3/4 view (7px wide rim around a 3x2 dark open mouth)
    ty = top_y
    for dx in range(-2, 3):
        put_px(img, cx + dx, ty, Y[0])

    # Row ty+1: upper rim + dark hollow interior
    put_px(img, cx - 3, ty + 1, Y[0])
    put_px(img, cx - 2, ty + 1, Y[4])
    for dx in (-1, 0, 1):
        put_px(img, cx + dx, ty + 1, DW[0])
    put_px(img, cx + 2, ty + 1, Y[3])
    put_px(img, cx + 3, ty + 1, Y[0])

    # Row ty+2: lower open throat + lit inner rim sides
    put_px(img, cx - 3, ty + 2, Y[0])
    put_px(img, cx - 2, ty + 2, Y[5])
    for dx in (-1, 0, 1):
        put_px(img, cx + dx, ty + 2, WD[0])
    put_px(img, cx + 2, ty + 2, Y[2])
    put_px(img, cx + 3, ty + 2, Y[0])

    # Row ty+3: curved front lip of open 3/4 mouth
    put_px(img, cx - 3, ty + 3, Y[0])
    put_px(img, cx - 2, ty + 3, Y[5])
    put_px(img, cx - 1, ty + 3, Y[4])
    put_px(img, cx + 0, ty + 3, Y[4])
    put_px(img, cx + 1, ty + 3, Y[3])
    put_px(img, cx + 2, ty + 3, Y[2])
    put_px(img, cx + 3, ty + 3, Y[0])

    # Row ty+4: short neck stem tapering into shoulder
    put_px(img, cx - 2, ty + 4, Y[0])
    put_px(img, cx - 1, ty + 4, Y[3])
    put_px(img, cx + 0, ty + 4, Y[2])
    put_px(img, cx + 1, ty + 4, Y[1])
    put_px(img, cx + 2, ty + 4, Y[0])

    # Row ty+5: neck-to-shoulder collar crease
    put_px(img, cx - 1, ty + 5, Y[3])
    put_px(img, cx + 0, ty + 5, Y[2])
    put_px(img, cx + 1, ty + 5, Y[1])


def build_gourd_canteen():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    Y = RAMPS["yellow"]
    WD = RAMPS["wood"]
    NV = RAMPS["navy"]
    SL = RAMPS["soil"]
    INK = RAMPS["ink"]

    # Ground contact shadow beneath both gourds
    draw_oval_shadow(
        img,
        [(10.0, 28.4, 6.4, 1.8), (22.0, 28.4, 6.4, 1.8), (16.0, 28.5, 4.0, 1.5)],
        SL[0],
        INK[0],
    )

    # Right gourd first, then left gourd side by side
    draw_single_gourd(img, cx=22, top_y=4, bot_y=27)
    draw_single_gourd(img, cx=10, top_y=3, bot_y=27)

    # Cast shadow from left gourd onto right gourd's inner edge
    for y in range(11, 22):
        if img.getpixel((18, y))[3] == 255 and img.getpixel((18, y)) != Y[0]:
            put_px(img, 18, y, Y[1])

    # Low leather sling cradling the lower third of both gourds (y=21..28)
    sling_mask = set()
    sling_top = {}
    sling_bot = {}
    for x in range(3, 30):
        # Top edge curves down across each gourd front in 3/4 perspective
        if 6 <= x <= 13 or 19 <= x <= 26:
            ty = 22
        else:
            ty = 21

        # Bottom follows the twin rounded gourd bases
        if x in (3, 29):
            by = 25
        elif x in (4, 28):
            by = 26
        elif x in (5, 15, 16, 17, 27):
            by = 27
        else:
            by = 28

        sling_top[x] = ty
        sling_bot[x] = by
        for y in range(ty, by + 1):
            sling_mask.add((x, y))

    # Leather side loops connecting low sling up to the broad strap ends
    for x in (2, 3):
        for y in range(16, 23):
            sling_mask.add((x, y))
    for x in (29, 30):
        for y in range(16, 23):
            sling_mask.add((x, y))

    for x, y in sling_mask:
        if is_border_4((x, y), sling_mask, 32, 32):
            put_px(img, x, y, WD[0])
            continue
        # Center vertical saddle-divider seam between the two gourds
        if x == 16:
            put_px(img, x, y, WD[0] if y >= 23 else WD[1])
            continue
        if x == 15:
            put_px(img, x, y, WD[2])
            continue
        if x == 17:
            put_px(img, x, y, WD[4] if y <= 24 else WD[3])
            continue

        ty = sling_top.get(x, 16)
        by = sling_bot.get(x, 23)
        local_u = ((x - 10) / 6.0) if x < 16 else ((x - 22) / 6.0)

        if y == ty + 1 and 4 <= x <= 28:
            # Rolled top leather rim highlight
            col = WD[5] if local_u < 0.35 else WD[4]
        elif y >= by - 1 or local_u > 0.58:
            col = WD[2] if local_u < 0.78 else WD[1]
        elif local_u < -0.15:
            col = WD[4]
        else:
            col = WD[3]
        put_px(img, x, y, col)

    # Fine saddle-stitch dots along the leather cradle
    for sx in (7, 10, 13):
        put_px(img, sx, 25, WD[6])
    for sx in (19, 22, 25):
        put_px(img, sx, 25, WD[5])

    # Subtle 1px strap cast shadow on the ochre gourd bellies right below the strap
    for x in range(4, 29):
        sy = 20 if (6 <= x <= 13 or 19 <= x <= 26) else 19
        cur = img.getpixel((x, sy))
        if cur in (Y[2], Y[3], Y[4]):
            put_px(img, x, sy, Y[1])

    # One broad indigo strap (5px tall) crossing both gourd fronts
    for x in range(3, 30):
        if 6 <= x <= 13 or 19 <= x <= 26:
            top_s = 15
        else:
            top_s = 14

        if x in (3, 29):
            for dy in range(5):
                put_px(img, x, top_s + dy, NV[0])
            continue

        put_px(img, x, top_s, NV[0])
        put_px(img, x, top_s + 4, NV[0])

        in_cleft = 15 <= x <= 17
        local_u = ((x - 10) / 6.0) if x < 16 else ((x - 22) / 6.0)

        if in_cleft:
            c_top, c_mid, c_bot = NV[2], NV[1], NV[1]
        elif local_u < -0.15:
            c_top = NV[5] if (x % 3 == 0) else NV[4]
            c_mid = NV[3]
            c_bot = NV[2]
        elif local_u < 0.38:
            c_top = NV[4] if (x % 3 == 0) else NV[3]
            c_mid = NV[2]
            c_bot = NV[2]
        else:
            c_top = NV[2]
            c_mid = NV[2]
            c_bot = NV[1]

        put_px(img, x, top_s + 1, c_top)
        put_px(img, x, top_s + 2, c_mid)
        put_px(img, x, top_s + 3, c_bot)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-desert-fez-stack (32x32)
# ---------------------------------------------------------------------------
def draw_slanted_fez(img, tcx, tcy, trx, try_, tslope, bcx, bcy, brx, bry, bslope):
    w, h = img.size
    MP = RAMPS["maple"]
    RD = RAMPS["red"]

    crown_mask = set()
    bot_mask = set()
    body_mask = set()

    for y in range(h):
        for x in range(w):
            ty_c = tcy + tslope * (x - tcx)
            if ((x - tcx) / trx) ** 2 + ((y - ty_c) / try_) ** 2 <= 1.0:
                crown_mask.add((x, y))

            by_c = bcy + bslope * (x - bcx)
            if ((x - bcx) / brx) ** 2 + ((y - by_c) / bry) ** 2 <= 1.0:
                bot_mask.add((x, y))

    # Connect stiff truncated-cone side walls between top crown and bottom brim
    steps = 40
    for i in range(steps + 1):
        t = i / float(steps)
        cx = tcx + t * (bcx - tcx)
        cy = tcy + t * (bcy - tcy)
        rx = trx + t * (brx - trx)
        ry = try_ + t * (bry - try_)
        sl = tslope + t * (bslope - tslope)
        for y in range(h):
            for x in range(w):
                yc = cy + sl * (x - cx)
                if ((x - cx) / rx) ** 2 + ((y - yc) / ry) ** 2 <= 1.0:
                    body_mask.add((x, y))

    body_mask |= crown_mask | bot_mask

    # Cast 1px dark felt shadow onto any lower fez right under this fez's bottom rim
    for x, y in body_mask:
        for sy in (y + 1, y + 2):
            if 0 <= sy < h and (x, sy) not in body_mask:
                prev = img.getpixel((x, sy))
                if prev[3] == 255 and prev in (RD[1], RD[2], RD[3], RD[4], MP[2], MP[3]):
                    put_px(img, x, sy, MP[1])

    # Find horizontal bounds per scanline for cylinder shading
    row_span = {}
    for x, y in body_mask:
        if y not in row_span:
            row_span[y] = [x, x]
        else:
            if x < row_span[y][0]:
                row_span[y][0] = x
            if x > row_span[y][1]:
                row_span[y][1] = x

    for x, y in body_mask:
        if is_border_4((x, y), body_mask, w, h):
            put_px(img, x, y, MP[0])
            continue

        if (x, y) in crown_mask:
            u = (x - tcx) / float(trx)
            is_front_ridge = (x, y + 1) not in crown_mask
            if is_front_ridge:
                # Sharp pressed-felt crown edge highlight
                if -0.55 <= u <= -0.05:
                    col = RD[5]
                elif u < 0.45:
                    col = RD[4]
                else:
                    col = RD[3]
            else:
                if u < -0.15:
                    col = RD[4] if (x + y) % 5 == 0 else RD[3]
                elif u < 0.42:
                    col = RD[3]
                else:
                    col = MP[3]
            put_px(img, x, y, col)
        else:
            x0, x1 = row_span[y]
            span = max(1.0, (x1 - x0) / 2.0)
            mid = (x0 + x1) / 2.0
            u = (x - mid) / span

            if u < -0.58:
                col = MP[3]
            elif u < -0.20:
                col = RD[3] if -0.44 <= u <= -0.26 else RD[2]
            elif u < 0.16:
                col = RD[2]
            elif u < 0.50:
                col = MP[2]
            else:
                col = MP[1]
            put_px(img, x, y, col)


def build_desert_fez_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    SL = RAMPS["soil"]
    INK = RAMPS["ink"]
    NV = RAMPS["navy"]
    MP = RAMPS["maple"]
    RD = RAMPS["red"]

    # Ground contact shadow under the slanted stack
    draw_oval_shadow(
        img,
        [(11.5, 27.6, 8.2, 2.0), (19.5, 26.8, 6.5, 1.8)],
        SL[0],
        INK[0],
    )

    # Bottom Fez #1: rests slightly tilted on the ground, flat crown exposed on left (Step 1)
    draw_slanted_fez(
        img,
        tcx=11.0, tcy=18.0, trx=6.2, try_=2.4, tslope=0.10,
        bcx=11.0, bcy=25.3, brx=7.8, bry=2.7, bslope=0.08,
    )

    # Middle Fez #2: nested cocked at a slant over Fez #1, flat crown exposed (Step 2)
    draw_slanted_fez(
        img,
        tcx=16.8, tcy=12.2, trx=6.2, try_=2.4, tslope=0.20,
        bcx=17.4, bcy=19.4, brx=7.7, bry=2.7, bslope=0.24,
    )

    # Top Fez #3: nested at a jauntier slant on top, full flat crown exposed (Step 3)
    draw_slanted_fez(
        img,
        tcx=22.0, tcy=6.2, trx=6.2, try_=2.5, tslope=0.26,
        bcx=22.4, bcy=13.5, brx=7.6, bry=2.7, bslope=0.30,
    )

    # Cast shadow on the red felt behind the heavy navy tassel down the front
    for y in range(10, 26):
        sx = 22 if y >= 16 else 21
        cur = img.getpixel((sx, y))
        if cur in (RD[1], RD[2], RD[3], RD[4], MP[2], MP[3]):
            put_px(img, sx, y, MP[1])

    # One heavy navy tassel anchored at center crown button (22, 6) draping down the front
    # Center crown knot/button
    put_px(img, 22, 5, NV[0])
    put_px(img, 21, 6, NV[4])
    put_px(img, 22, 6, NV[3])
    put_px(img, 23, 6, NV[0])
    put_px(img, 22, 7, NV[1])

    # Thick braided cord sweeping forward-left over top crown rim
    cord_pts = [
        (20, 7, 3),
        (19, 8, 3),
        (18, 9, 3),
        (18, 10, 3),
        (18, 11, 3),
        (18, 12, 3),
        (18, 13, 3),
    ]
    for lx, y, width in cord_pts:
        put_px(img, lx, y, NV[0])
        put_px(img, lx + 1, y, NV[4] if y <= 10 else NV[3])
        put_px(img, lx + 2, y, NV[0])
    put_px(img, 20, 6, NV[0])
    put_px(img, 21, 7, NV[2])
    put_px(img, 21, 8, NV[0])

    # Bound tassel bell / cinch cap (y=14..16, x=17..21)
    for x in range(17, 22):
        put_px(img, x, 14, NV[0] if x in (17, 21) else (NV[4] if x == 18 else NV[2]))
    # Decorative wrapped binding band at y=15
    put_px(img, 17, 15, NV[0])
    put_px(img, 18, 15, NV[5])
    put_px(img, 19, 15, NV[4])
    put_px(img, 20, 15, NV[3])
    put_px(img, 21, 15, NV[0])

    put_px(img, 16, 16, NV[0])
    put_px(img, 17, 16, NV[4])
    put_px(img, 18, 16, NV[3])
    put_px(img, 19, 16, NV[2])
    put_px(img, 20, 16, NV[1])
    put_px(img, 21, 16, NV[0])

    # Heavy multi-strand navy fringe hanging down the front (y=17..26, x=16..22)
    for y in range(17, 25):
        put_px(img, 16, y, NV[0])
        put_px(img, 17, y, NV[4] if y <= 21 else NV[3])
        put_px(img, 18, y, NV[2] if y % 2 == 0 else NV[3])
        put_px(img, 19, y, NV[3] if y <= 22 else NV[2])
        put_px(img, 20, y, NV[1])
        put_px(img, 21, y, NV[2] if y <= 20 else NV[1])
        put_px(img, 22, y, NV[0])

    # Staggered bottom fringe tips with watertight navy[0] outline
    # Row y=25
    put_px(img, 16, 25, NV[0])
    put_px(img, 17, 25, NV[3])
    put_px(img, 18, 25, NV[0])
    put_px(img, 19, 25, NV[2])
    put_px(img, 20, 25, NV[0])
    put_px(img, 21, 25, NV[1])
    put_px(img, 22, 25, NV[0])
    # Row y=26
    put_px(img, 17, 26, NV[0])
    put_px(img, 19, 26, NV[0])
    put_px(img, 21, 26, NV[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-oasis-almond-blossom (32x48)
# ---------------------------------------------------------------------------
def add_thick_segment(mask, x0, y0, r0, x1, y1, r1, w, h):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
    for i in range(steps + 1):
        t = i / float(steps)
        cx = x0 + t * (x1 - x0)
        cy = y0 + t * (y1 - y0)
        r = r0 + t * (r1 - r0)
        r2 = r * r
        for y in range(max(0, int(cy - r - 1)), min(h, int(cy + r + 2))):
            for x in range(max(0, int(cx - r - 1)), min(w, int(cx + r + 2))):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    mask.add((x, y))


def draw_blossom_cluster(img, lobes, bumps, flowerets, cx, y_min, y_max, rx_ref):
    w, h = img.size
    PK = RAMPS["pink"]
    WH = RAMPS["white"]

    mask = set()
    for lcx, lcy, lrx, lry in lobes:
        for y in range(h):
            for x in range(w):
                if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                    mask.add((x, y))
    for bx, by, br in bumps:
        for y in range(h):
            for x in range(w):
                if (x - bx) ** 2 + (y - by) ** 2 <= br * br:
                    mask.add((x, y))

    interior = {pt for pt in mask if not is_border_4(pt, mask, w, h)}

    for x, y in mask:
        if (x, y) not in interior:
            put_px(img, x, y, PK[0])
            continue

        v = (y - y_min) / float(max(1, y_max - y_min))
        u = (x - cx) / float(rx_ref)
        light = (1.0 - v) * 0.76 + (0.28 - u * 0.36) * 0.24

        # 3/4 top plane vs mid-front blossom puffs vs shaded underside
        if light > 0.72:
            col = WH[6] if ((x * 3 + y * 5) % 4 != 0) else PK[5]
        elif light > 0.52:
            col = PK[5]
        elif light > 0.36:
            col = PK[4]
        elif light > 0.22:
            col = PK[3]
        elif light > 0.11:
            col = PK[2]
        else:
            col = PK[1]
        put_px(img, x, y, col)

    # Soft internal puff-layer contour arcs for billowing 3D depth
    for lcx, lcy, lrx, lry in lobes[:2]:
        for x, y in interior:
            d = ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2
            if 0.80 <= d <= 1.02 and y > lcy + 1:
                cur = img.getpixel((x, y))
                if cur == PK[5]:
                    put_px(img, x, y, PK[4])
                elif cur == PK[4]:
                    put_px(img, x, y, PK[3])

    # Individual 5-petal almond flowerets across the sunlit top & front planes
    for fx, fy, tier in flowerets:
        if (fx, fy) not in interior:
            continue
        if tier == "top":
            c_center = PK[3]
            c_hi = WH[6]
            c_lo = PK[5]
        elif tier == "mid":
            c_center = PK[2]
            c_hi = PK[5]
            c_lo = PK[4]
        else:
            c_center = PK[1]
            c_hi = PK[4]
            c_lo = PK[3]

        put_px(img, fx, fy, c_center)
        for px, py, pcol in (
            (fx, fy - 1, c_hi),
            (fx - 1, fy, c_hi),
            (fx + 1, fy, c_lo),
            (fx, fy + 1, c_lo),
        ):
            if (px, py) in interior:
                put_px(img, px, py, pcol)


def build_oasis_almond_blossom():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    w, h = img.size
    DW = RAMPS["darkwood"]
    PK = RAMPS["pink"]
    SL = RAMPS["soil"]
    INK = RAMPS["ink"]

    # Ground contact shadow beneath the low-forking root flare
    draw_oval_shadow(
        img,
        [(16.0, 44.2, 7.6, 2.0), (11.0, 44.0, 3.2, 1.4), (21.5, 44.0, 3.2, 1.4)],
        SL[0],
        INK[0],
    )

    # Short trunk forking close to the sand (y=36..37) into two dark gnarled limbs
    wood_mask = set()
    # Root toes on the sand
    add_thick_segment(wood_mask, 14.5, 41.0, 2.0, 9.8, 43.6, 1.1, w, h)
    add_thick_segment(wood_mask, 15.8, 41.5, 1.8, 15.2, 44.2, 1.1, w, h)
    add_thick_segment(wood_mask, 17.2, 41.0, 2.0, 22.2, 43.6, 1.1, w, h)

    # Short sturdy trunk base (y=36..42)
    add_thick_segment(wood_mask, 15.8, 42.0, 2.8, 15.6, 36.8, 2.7, w, h)

    # Left dark limb curving outward & upward into the left blossom cluster
    add_thick_segment(wood_mask, 14.8, 37.0, 2.3, 11.2, 33.2, 2.0, w, h)
    add_thick_segment(wood_mask, 11.2, 33.2, 2.0, 9.2, 28.0, 1.8, w, h)
    add_thick_segment(wood_mask, 9.2, 28.0, 1.8, 8.2, 22.0, 1.6, w, h)
    add_thick_segment(wood_mask, 8.2, 22.5, 1.4, 5.2, 18.5, 1.1, w, h)
    add_thick_segment(wood_mask, 8.6, 22.5, 1.4, 11.5, 18.8, 1.1, w, h)

    # Right dark limb curving outward & upward into the right blossom cluster
    add_thick_segment(wood_mask, 16.8, 37.2, 2.2, 20.2, 33.8, 1.9, w, h)
    add_thick_segment(wood_mask, 20.2, 33.8, 1.9, 22.4, 28.8, 1.7, w, h)
    add_thick_segment(wood_mask, 22.4, 28.8, 1.7, 23.4, 24.0, 1.5, w, h)
    add_thick_segment(wood_mask, 23.2, 24.5, 1.3, 20.2, 21.0, 1.1, w, h)
    add_thick_segment(wood_mask, 23.6, 24.5, 1.3, 26.8, 21.2, 1.1, w, h)

    wood_border = {pt for pt in wood_mask if is_border_4(pt, wood_mask, w, h)}
    for x, y in wood_mask:
        if (x, y) in wood_border:
            put_px(img, x, y, DW[0])
            continue

        tl_edge = (x - 1, y) in wood_border or (x, y - 1) in wood_border
        br_edge = (x + 1, y) in wood_border or (x, y + 1) in wood_border

        if tl_edge and not br_edge:
            col = DW[5] if (y in (28, 29, 32, 38, 39) and x < 22) else DW[4]
        elif br_edge and not tl_edge:
            col = DW[1]
        else:
            col = DW[3] if ((x + y) % 3 == 0) else DW[2]
        put_px(img, x, y, col)

    # Broad Cluster 1 (Left limb tip): x=1..15, y=3..21
    left_lobes = [
        (8.0, 8.6, 5.8, 5.1),
        (5.2, 13.0, 4.2, 4.8),
        (11.0, 12.6, 4.1, 4.6),
        (8.0, 16.4, 5.4, 4.5),
    ]
    left_bumps = [
        (3.2, 6.2, 2.0),
        (12.6, 6.4, 1.9),
        (2.6, 15.8, 1.9),
        (13.0, 16.5, 1.9),
    ]
    left_flowerets = [
        (5, 6, "top"),
        (10, 7, "top"),
        (7, 10, "top"),
        (4, 12, "mid"),
        (12, 12, "mid"),
        (8, 15, "mid"),
        (5, 17, "low"),
        (11, 17, "low"),
    ]
    draw_blossom_cluster(
        img, left_lobes, left_bumps, left_flowerets,
        cx=8.0, y_min=3, y_max=21, rx_ref=7.0,
    )

    # Broad Cluster 2 (Right limb tip): x=17..30, y=6..24 (1px clean cleft at x=16)
    right_lobes = [
        (23.5, 11.6, 5.5, 5.0),
        (20.6, 15.4, 3.8, 4.6),
        (26.5, 15.8, 3.8, 4.8),
        (23.5, 19.3, 5.2, 4.5),
    ]
    right_bumps = [
        (19.2, 9.2, 1.9),
        (28.0, 9.6, 1.9),
        (18.6, 18.5, 1.8),
        (28.4, 19.2, 1.9),
    ]
    right_flowerets = [
        (21, 9, "top"),
        (26, 10, "top"),
        (23, 13, "top"),
        (19, 15, "mid"),
        (27, 15, "mid"),
        (23, 18, "mid"),
        (20, 20, "low"),
        (26, 20, "low"),
    ]
    draw_blossom_cluster(
        img, right_lobes, right_bumps, right_flowerets,
        cx=23.5, y_min=6, y_max=24, rx_ref=6.8,
    )

    # Keep a clean separation at x=16 where the two broad clusters nearly kiss
    # by ensuring any pixel on x=15 or x=17 touching transparency is properly outlined
    for cx_edge in (15, 16, 17):
        for y in range(3, 26):
            if cx_edge == 16 and img.getpixel((16, y))[3] == 255:
                img.putpixel((16, y), (0, 0, 0, 0))
    for x in (15, 17):
        for y in range(3, 26):
            if img.getpixel((x, y))[3] == 255:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if img.getpixel((nx, ny))[3] == 0:
                        put_px(img, x, y, PK[0])
                        break

    # Subtle dark branch tips tucking up into the shaded blossom undersides
    for bx, by, bcol in (
        (7, 20, DW[2]), (8, 20, DW[1]), (8, 19, DW[0]),
        (23, 23, DW[2]), (24, 23, DW[1]), (23, 22, DW[0]),
    ):
        put_px(img, bx, by, bcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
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
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm Pillow drawing readiness
    _ = ImageDraw

    sprites = [
        ("fa-sun-dried-gourd-canteen", (32, 32), build_gourd_canteen()),
        ("fa-desert-fez-stack", (32, 32), build_desert_fez_stack()),
        ("fa-oasis-almond-blossom", (32, 48), build_oasis_almond_blossom()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()