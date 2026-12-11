import math
import os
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


PAL = {}
VALID_RGBS = set()
for _ramp, _shades in PALETTE_HEX.items():
    PAL[_ramp] = []
    for _hex in _shades:
        _c = hex_to_rgba(_hex)
        PAL[_ramp].append(_c)
        VALID_RGBS.add(_c[:3])


def px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img, x1, x2, y, c):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, c)


def vline(img, x, y1, y2, c):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, c)


def draw_pole_sleeve():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    ch = PAL["cha"]
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Soft opaque ground contact shadow
    hline(img, 2, 21, 13, pav[0])
    hline(img, 3, 20, 13, ink[0])
    hline(img, 5, 19, 14, pav[0])
    hline(img, 20, 25, 14, pav[0])
    hline(img, 21, 28, 13, pav[0])
    hline(img, 21, 25, 13, ink[0])
    hline(img, 26, 29, 11, pav[0])

    # Chestnut leather sleeve main cylindrical body (3/4 top-down: top plane y=4..6, front face y=7..11)
    draw.rectangle([3, 3, 19, 12], fill=fw[2], outline=fw[0])
    # Rounded stitched closed left tail (x=1..2)
    vline(img, 1, 6, 10, fw[0])
    px(img, 2, 4, fw[0])
    px(img, 2, 5, fw[3])
    px(img, 2, 6, fw[3])
    px(img, 2, 7, fw[2])
    px(img, 2, 8, fw[2])
    px(img, 2, 9, fw[1])
    px(img, 2, 10, fw[1])
    px(img, 2, 11, fw[0])

    # Top plane of leather sleeve (y=4..6, lit from top-left)
    hline(img, 3, 18, 4, fw[4])
    hline(img, 5, 11, 4, fw[5])
    hline(img, 3, 13, 5, fw[4])
    hline(img, 14, 18, 5, fw[3])
    hline(img, 3, 18, 6, fw[3])
    px(img, 8, 5, fw[3])
    px(img, 9, 6, fw[2])

    # Front face of leather sleeve (y=7..11) + stitched welt seam along y=7
    hline(img, 3, 18, 7, fw[2])
    for sx in (6, 8, 10, 14, 16):
        px(img, sx, 7, cr[4])
    hline(img, 3, 18, 8, fw[2])
    hline(img, 6, 10, 8, fw[3])
    hline(img, 3, 18, 9, fw[2])
    hline(img, 3, 18, 10, fw[1])
    hline(img, 4, 18, 11, fw[1])
    px(img, 3, 11, fw[0])
    hline(img, 3, 19, 12, fw[0])

    # Two dark leather cinch straps with brass buckles (x=4 and x=12)
    for bx in (4, 12):
        px(img, bx, 3, fw[0])
        px(img, bx, 4, ch[4])
        px(img, bx, 5, ch[3])
        px(img, bx, 6, yl[4])
        px(img, bx, 7, yl[2])
        vline(img, bx, 8, 11, ch[1])
        px(img, bx, 12, fw[0])

    # Dark interior hollow of the open right sleeve mouth (x=18..20, y=4..12)
    vline(img, 19, 4, 11, dw[0])
    vline(img, 20, 4, 12, dw[0])
    px(img, 18, 5, dw[1])
    px(img, 18, 8, dw[1])
    px(img, 18, 10, dw[1])

    # Three blunt pine poles projecting different distances from the open mouth:
    # Pole 1 (back/upper pole, projects medium-far to x=27, y=3..6)
    hline(img, 20, 26, 3, cd[0])
    hline(img, 19, 25, 4, cr[5])
    px(img, 22, 4, cd[6])
    hline(img, 19, 25, 5, cd[4])
    px(img, 23, 5, cd[3])
    # Blunt end-grain disc of Pole 1 at x=26..27
    px(img, 26, 4, cr[4])
    px(img, 26, 5, cd[5])
    vline(img, 27, 4, 5, cd[0])
    hline(img, 20, 26, 6, cd[0])

    # Pole 2 (middle/longest pole, projects furthest right to x=30, y=6..10)
    hline(img, 20, 29, 6, cd[0])
    hline(img, 19, 27, 7, cr[5])
    px(img, 22, 7, cd[6])
    px(img, 25, 7, cd[6])
    hline(img, 19, 27, 8, cd[5])
    px(img, 21, 8, cd[4])
    px(img, 24, 8, cd[4])
    hline(img, 19, 27, 9, cd[3])
    px(img, 26, 9, cd[2])
    # Blunt oval end-grain face of Pole 2 at x=28..29, capped at x=30
    px(img, 28, 7, cr[4])
    px(img, 29, 7, cr[4])
    px(img, 28, 8, cd[3])
    px(img, 29, 8, cr[4])
    px(img, 28, 9, cd[5])
    px(img, 29, 9, cd[4])
    vline(img, 30, 7, 9, cd[0])
    hline(img, 25, 29, 10, cd[0])

    # Pole 3 (front/nearest pole, projects shortest distance to x=25, y=9..13)
    hline(img, 19, 24, 9, cd[0])
    hline(img, 19, 22, 10, cd[6])
    px(img, 20, 10, cr[5])
    hline(img, 19, 22, 11, cd[4])
    hline(img, 19, 22, 12, cd[2])
    # Blunt oval end-grain face of Pole 3 at x=23..24, capped at x=25
    px(img, 23, 10, cr[4])
    px(img, 24, 10, cr[4])
    px(img, 23, 11, cd[3])
    px(img, 24, 11, cd[5])
    px(img, 23, 12, cd[4])
    px(img, 24, 12, cd[3])
    vline(img, 25, 10, 12, cd[0])
    hline(img, 20, 24, 13, cd[0])

    # Leather sleeve open cuff overlapping the left base of the poles (x=18..19)
    px(img, 18, 4, fw[3])
    px(img, 18, 5, fw[3])
    px(img, 18, 6, fw[2])
    px(img, 18, 7, fw[2])
    px(img, 18, 8, fw[2])
    px(img, 18, 9, fw[1])
    px(img, 18, 10, fw[1])
    px(img, 18, 11, fw[1])
    px(img, 18, 12, fw[0])
    px(img, 19, 12, fw[1])
    px(img, 19, 13, fw[0])

    # Curled-back leather closure flap (curls up at mouth x=19..21 and folds back left onto x=14..19, y=1..6)
    hline(img, 14, 18, 6, fw[1])  # cast shadow of flap on top of sleeve
    hline(img, 17, 19, 1, fw[0])
    hline(img, 15, 16, 2, fw[0])
    hline(img, 17, 18, 2, fw[4])
    hline(img, 19, 20, 2, fw[5])  # bright outer leather bend highlight
    px(img, 21, 2, fw[0])

    px(img, 14, 3, fw[0])
    hline(img, 15, 18, 3, cd[5])  # exposed pale suede underside of curled flap
    px(img, 19, 3, fw[4])
    px(img, 20, 3, fw[2])
    px(img, 21, 3, fw[0])

    px(img, 14, 4, fw[0])
    px(img, 15, 4, yl[4])         # brass snap clasp on flap tip
    hline(img, 16, 18, 4, cd[4])  # suede underside shading
    px(img, 19, 4, fw[0])
    px(img, 20, 4, dw[0])

    hline(img, 14, 18, 5, fw[0])

    return img


def draw_rocking_washbasin():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bl = PAL["blue"]
    gl = PAL["glass"]
    st = PAL["stone"]
    sl = PAL["steel"]
    cr = PAL["cream"]
    fw = PAL["floorwood"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadows (opaque dark ramp shades)
    hline(img, 7, 12, 21, pav[0])
    hline(img, 35, 40, 21, pav[0])
    hline(img, 11, 40, 29, pav[0])
    hline(img, 16, 39, 29, ink[0])
    hline(img, 15, 40, 30, pav[0])
    hline(img, 31, 39, 30, ink[0])

    # 1. Back curved ash runner (sweeping left-to-right behind the basin, upturned rocker ends visible)
    for x in range(4, 44):
        dx = x - 23.5
        y_top = int(round(19.6 - 0.015 * dx * dx))
        if x in (4, 43):
            vline(img, x, y_top + 1, y_top + 3, st[0])
        else:
            px(img, x, y_top, st[0])
            px(img, x, y_top + 1, st[6] if x < 16 else st[5])
            px(img, x, y_top + 2, st[4] if x < 24 else st[3])
            px(img, x, y_top + 3, st[2])
            px(img, x, y_top + 4, st[0])

    # Cross-stretchers joining back runner to front cradle under basin flanks
    for sx in (11, 35):
        draw.rectangle([sx, 19, sx + 2, 23], fill=st[3], outline=st[0])
        px(img, sx + 1, 20, st[4])

    # 2. Steel side loop handles on left and right ends of washbasin
    # Left handle (x=4..8, y=8..13)
    hline(img, 5, 7, 8, sl[0])
    hline(img, 5, 7, 9, sl[5])
    vline(img, 4, 9, 11, sl[0])
    vline(img, 5, 10, 11, sl[4])
    hline(img, 5, 7, 12, sl[2])
    hline(img, 5, 7, 13, sl[0])
    # Right handle (x=39..43, y=8..13)
    hline(img, 40, 42, 8, sl[0])
    hline(img, 40, 42, 9, sl[4])
    vline(img, 43, 9, 11, sl[0])
    vline(img, 42, 10, 11, sl[3])
    hline(img, 40, 42, 12, sl[1])
    hline(img, 40, 42, 13, sl[0])

    # 3. Oval blue washbasin tapered body (3/4 top-down: wide oval top plane y=3..15, curved front wall y=13..23)
    cx = 23.5
    body_mask = set()
    for y in range(4, 24):
        # Interpolate horizontal cross-section from top rim (cy=9, rx=16.5, ry=6) to bottom tub (cy=18.5, rx=12.4, ry=4.7)
        best_inside = False
        for t_step in range(0, 21):
            t = t_step / 20.0
            ecy = 9.0 + t * 9.5
            erx = 16.5 - t * 4.1
            ery = 6.0 - t * 1.3
            dy = (y - ecy) / ery
            if abs(dy) <= 1.0:
                max_dx = erx * math.sqrt(max(0.0, 1.0 - dy * dy))
                x_min = int(math.ceil(cx - max_dx))
                x_max = int(math.floor(cx + max_dx))
                for x in range(x_min, x_max + 1):
                    body_mask.add((x, y))

    # Shade basin outer wall
    for (x, y) in body_mask:
        # Compute local horizontal span at this y
        xs = [bx for (bx, by) in body_mask if by == y]
        xmin, xmax = min(xs), max(xs)
        hw = max(1.0, (xmax - xmin) / 2.0)
        mid = (xmin + xmax) / 2.0
        nx = (x - mid) / hw  # -1.0 left .. +1.0 right

        if nx < -0.72:
            c = bl[3] if y < 18 else bl[2]
        elif nx < -0.45:
            c = bl[5] if y < 18 else bl[4]  # specular enamel highlight band
        elif nx < -0.05:
            c = bl[4] if y < 19 else bl[3]
        elif nx < 0.42:
            c = bl[3] if y < 19 else bl[2]
        elif nx < 0.78:
            c = bl[2] if y < 20 else bl[1]
        else:
            c = bl[1]
        px(img, x, y, c)

    # Stamped decorative bead rib around mid-belly of blue basin
    for x in range(10, 38):
        dx_n = (x - cx) / 14.5
        if abs(dx_n) <= 1.0:
            y_rib = int(round(14.0 + 4.3 * math.sqrt(1.0 - dx_n * dx_n)))
            if (x, y_rib) in body_mask and (x, y_rib + 1) in body_mask:
                px(img, x, y_rib, bl[1])
                px(img, x, y_rib + 1, bl[5] if x < 22 else (bl[4] if x < 31 else bl[2]))

    # Outline outer silhouette of blue washbasin body with blue[0]
    for (x, y) in body_mask:
        if (x - 1, y) not in body_mask or (x + 1, y) not in body_mask or (x, y - 1) not in body_mask or (x, y + 1) not in body_mask:
            px(img, x, y, bl[0])

    # Top plane of oval washbasin: rolled rim + concave inner wall + soapy washwater (y=3..15)
    rim_outer = set()
    rim_inner = set()
    for y in range(3, 16):
        for x in range(6, 42):
            d_out = ((x - cx) / 16.6) ** 2 + ((y - 9.0) / 6.0) ** 2
            d_in = ((x - cx) / 14.3) ** 2 + ((y - 9.0) / 4.4) ** 2
            if d_out <= 1.0:
                rim_outer.add((x, y))
            if d_in <= 1.0:
                rim_inner.add((x, y))

    # Draw rolled enamel rim
    for (x, y) in rim_outer - rim_inner:
        if (x - 1, y) not in rim_outer or (x + 1, y) not in rim_outer or (x, y - 1) not in rim_outer or (x, y + 1) not in rim_outer:
            if y <= 10 or (x, y + 1) not in body_mask:
                px(img, x, y, bl[0])
            else:
                px(img, x, y, bl[1])
        else:
            if x < 24 and y <= 8:
                px(img, x, y, cw[5] if (12 <= x <= 19 and y <= 5) else bl[5])
            elif x < 30 and y <= 13:
                px(img, x, y, bl[5] if y >= 12 and x < 22 else bl[4])
            else:
                px(img, x, y, bl[3])

    # Draw inner concave basin wall & soapy water surface
    for (x, y) in rim_inner:
        nx = (x - cx) / 14.3
        # Inner lip outline just inside rolled rim
        if (x, y - 1) not in rim_inner:
            px(img, x, y, bl[0])
            continue
        # Water ellipse sits 2px lower than top inner rim
        d_water = ((x - cx) / 13.8) ** 2 + ((y - 10.3) / 3.7) ** 2
        if d_water <= 1.0:
            if nx < -0.55:
                wc = gl[3]
            elif nx < 0.25:
                wc = gl[4]
            else:
                wc = gl[5]
            px(img, x, y, wc)
        else:
            # Concave inner metal wall: left shaded from top-left light, right illuminated
            if nx < -0.3:
                ic = bl[1]
            elif nx < 0.2:
                ic = bl[2]
            elif nx < 0.65:
                ic = bl[3]
            else:
                ic = bl[4]
            px(img, x, y, ic)

    # Water ripples and soap suds highlights inside top plane
    hline(img, 14, 19, 9, gl[5])
    hline(img, 25, 31, 9, gl[6])
    hline(img, 27, 33, 11, gl[6])
    hline(img, 13, 16, 11, gl[5])
    for sx, sy in ((15, 10), (16, 9), (23, 10), (24, 11), (29, 10)):
        px(img, sx, sy, wh[6])
    px(img, 25, 10, wh[5])

    # Reinforce front inner rim edge separating water from front rolled rim
    for (x, y) in rim_inner:
        if (x, y + 1) not in rim_inner:
            px(img, x, y, bl[1])

    # 4. Cradle blocks supporting basin on the front ash runner
    for bx, lit in ((13, True), (31, False)):
        draw.rectangle([bx, 20, bx + 3, 25], fill=st[4] if lit else st[3], outline=st[0])
        hline(img, bx + 1, bx + 2, 21, st[5] if lit else st[4])
        px(img, bx + 2, 23, st[2])

    # 5. Wooden wedge holding the front runner still (tucked under right curve x=30..40, y=24..29)
    runner_y_top = {}
    for x in range(3, 45):
        dx = x - 23.5
        runner_y_top[x] = int(round(24.4 - 0.021 * dx * dx))

    # Draw warm heartwood chock wedge (floorwood ramp) jammed tightly from the right under runner
    px(img, 30, 28, fw[0])
    px(img, 30, 29, fw[0])
    for x in range(31, 40):
        y_rbot = runner_y_top[x] + 4
        y_wtop = max(24, y_rbot)
        px(img, x, y_wtop, fw[0])
        if y_wtop + 1 <= 28:
            # 3/4 sloped top ledge of wedge pressed against runner underside
            px(img, x, y_wtop + 1, fw[5] if x < 36 else fw[4])
        for wy in range(y_wtop + 2, 29):
            # Front triangular face + shaded right butt face
            if x == 39:
                px(img, x, wy, fw[1])
            elif wy == y_wtop + 2:
                px(img, x, wy, fw[3])
            else:
                px(img, x, wy, fw[2])
        px(img, x, 29, fw[0])
    # Right vertical butt edge of wedge at x=40
    vline(img, 40, 24, 29, fw[0])
    px(img, 39, 24, fw[4])
    px(img, 39, 23, fw[0])

    # 6. Front curved ash runner sweeping across x=3..44 (3/4 top bevel + front face)
    for x in range(3, 45):
        yt = runner_y_top[x]
        if x in (3, 44):
            vline(img, x, yt + 1, yt + 3, st[0])
        else:
            px(img, x, yt, st[0])
            # 3/4 top bevel plane of curved ash runner
            px(img, x, yt + 1, st[6] if x < 26 else st[5])
            # Front beam face with subtle ash grain
            c_mid = st[4] if x < 28 else st[3]
            if x in (9, 10, 20, 21, 35, 36):
                c_mid = st[3] if x < 28 else st[2]
            px(img, x, yt + 2, c_mid)
            px(img, x, yt + 3, st[3] if x < 25 else st[2])
            px(img, x, yt + 4, st[0])

    # Re-accent crisp 3/4 forward top lip of the chock wedge right under runner bottom outline
    for x in range(32, 39):
        y_lip = runner_y_top[x] + 5
        if y_lip <= 28:
            px(img, x, y_lip, fw[5] if x < 36 else fw[4])

    # 7. Cream shirt draped over the near rim of the blue washbasin (x=14..26, y=10..24)
    # Cast shadow of hanging shirt on the blue basin front wall
    vline(img, 25, 15, 21, bl[0])
    vline(img, 26, 16, 20, bl[1])
    hline(img, 19, 25, 22, bl[0])

    # Damp shirt tail dipping back into the soapy washwater (y=10..12)
    hline(img, 17, 22, 10, cr[2])
    px(img, 16, 10, wh[6])
    px(img, 23, 10, wh[6])
    hline(img, 16, 23, 11, cr[3])
    px(img, 15, 11, cr[0])
    px(img, 24, 11, cr[0])
    hline(img, 15, 24, 12, cr[4])
    hline(img, 17, 21, 12, cr[5])
    px(img, 14, 12, cr[0])
    px(img, 25, 12, cr[0])

    # Bunched fabric folds cresting the thick front rolled rim (y=13..15)
    for ry, left_x, right_x in ((13, 14, 25), (14, 14, 25), (15, 14, 25)):
        px(img, left_x, ry, cr[0])
        px(img, right_x, ry, cr[0])
        for sx in range(left_x + 1, right_x):
            px(img, sx, ry, cr[6] if sx < 20 else cr[5])
    # Fold crease and collar placket detail at crest
    px(img, 19, 13, cr[3])
    px(img, 20, 14, cr[3])
    px(img, 21, 15, cr[2])
    px(img, 22, 14, cr[1])  # tiny collar button

    # Hanging shirt torso pleats on right (x=18..25, y=16..21)
    for sy in range(16, 21):
        px(img, 18, sy, cr[4])
        px(img, 19, sy, cr[5])
        px(img, 20, sy, cr[3])
        px(img, 21, sy, cr[4])
        px(img, 22, sy, cr[5])
        px(img, 23, sy, cr[3])
        px(img, 24, sy, cr[2])
        px(img, 25, sy, cr[0])
    hline(img, 18, 24, 21, cr[0])
    px(img, 19, 21, cr[3])
    px(img, 20, 21, cr[2])
    hline(img, 19, 21, 22, cr[0])

    # Dangling left shirt sleeve & buttoned cuff overlapping upper edge of front runner (x=13..18, y=15..24)
    sleeve_rows = [
        (16, 14, 18),
        (17, 14, 18),
        (18, 13, 18),
        (19, 13, 18),
        (20, 13, 17),
        (21, 13, 17),
        (22, 13, 17),
        (23, 13, 16),
    ]
    for sy, lx, rx in sleeve_rows:
        px(img, lx, sy, cr[0])
        px(img, rx, sy, cr[0])
        for sx in range(lx + 1, rx):
            if sy == 21:
                px(img, sx, sy, cr[2])  # cuff wrist seam
            elif sx == lx + 1:
                px(img, sx, sy, cr[6] if sy < 21 else cr[5])
            elif sx == rx - 1:
                px(img, sx, sy, cr[3])
            else:
                px(img, sx, sy, cr[5] if sy < 21 else cr[4])
    hline(img, 13, 16, 24, cr[0])

    return img


def draw_stump_lantern():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    kr = PAL["kuro"]
    wh = PAL["white"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadow under squat stump and flared roots
    hline(img, 2, 29, 28, pav[0])
    hline(img, 3, 28, 29, ink[0])
    hline(img, 5, 26, 30, pav[0])
    hline(img, 9, 22, 30, ink[0])

    # 1. Squat split stump outer trunk silhouette & gnarled bark (x=2..29, y=7..29)
    stump_mask = set()
    for y in range(7, 29):
        t = (y - 7) / 21.0
        # Squat trunk flares gently out into root buttresses near base
        flare = 1.5 * (t ** 2.2)
        half_w = 11.4 + flare
        # Root lobes at bottom
        for x in range(2, 30):
            dx = abs(x - 15.5)
            max_y = 28
            if x in (2, 29):
                if 25 <= y <= 27:
                    stump_mask.add((x, y))
                continue
            if dx <= half_w:
                # Scalloped root toes along bottom row y=28
                if y == 28 and x in (5, 11, 20, 26):
                    continue
                stump_mask.add((x, y))

    # Fill outer bark with vertical furrows & top-left lighting
    for (x, y) in stump_mask:
        if x < 10:
            # Top-left lit bark ridges
            if x in (4, 7):
                c = wd[4] if y < 20 else wd[3]
            elif x in (5, 8):
                c = wd[3] if y < 22 else wd[2]
            else:
                c = dw[2]
        elif x < 22:
            c = wd[2] if (x % 3 == 0) else dw[2]
        else:
            # Shaded right bark flank
            if x in (23, 26):
                c = dw[4] if y < 18 else dw[3]
            elif x in (24, 27):
                c = dw[2]
            else:
                c = dw[1]
        px(img, x, y, c)

    # Outline outer bark silhouette in darkwood[0]
    for (x, y) in stump_mask:
        if (x - 1, y) not in stump_mask or (x + 1, y) not in stump_mask or (x, y - 1) not in stump_mask or (x, y + 1) not in stump_mask:
            px(img, x, y, dw[0])

    # Exposed vertical split cracks on left and right bark flanks ("split stump")
    for sy in range(13, 24):
        px(img, 5, sy, dw[0])
        px(img, 6, sy, cd[3] if sy < 19 else cd[2])
    for sy in range(13, 23):
        px(img, 25, sy, cd[2] if sy < 18 else fw[1])
        px(img, 26, sy, dw[0])

    # 2. Broad front notch carved/split into the front face (x=8..23, y=12..25)
    # Jagged split bark borders framing the broad notch at x=8 and x=23
    for ny in range(12, 26):
        px(img, 7 + (1 if ny in (14, 19, 23) else 0), ny, dw[0])
        px(img, 24 - (1 if ny in (15, 20, 24) else 0), ny, dw[0])

    # Split-wood left inner cheek wall (x=8..10, y=12..24) catching warm lantern glow
    for ny in range(12, 25):
        px(img, 8, ny, cd[3] if ny < 17 else fw[3])
        px(img, 9, ny, fw[4] if 16 <= ny <= 22 else cd[3])
        px(img, 10, ny, og[3] if 17 <= ny <= 22 else fw[2])

    # Split-wood right inner cheek wall (x=21..23, y=12..24) catching top-left & lantern light
    for ny in range(12, 25):
        px(img, 21, ny, og[3] if 17 <= ny <= 22 else fw[2])
        px(img, 22, ny, og[4] if 17 <= ny <= 21 else fw[4])
        px(img, 23, ny, cd[3] if ny < 17 else fw[3])

    # Recessed back wall inside the notch (x=10..21, y=12..22) with warm amber halo behind lantern
    for ny in range(12, 23):
        for nx in range(10, 22):
            dist = math.hypot(nx - 15.5, ny - 19.0)
            if ny <= 13:
                c = dw[1]
            elif dist < 5.2:
                c = fw[3]
            elif dist < 6.8:
                c = fw[2]
            elif dist < 8.2:
                c = fw[1]
            else:
                c = dw[2]
            px(img, nx, ny, c)

    # 3/4 horizontal split-wood floor shelf of the notch (x=8..23, y=23..25) cradling the lantern
    for ny in range(23, 26):
        for nx in range(8, 24):
            d_glow = abs(nx - 15.5)
            if ny == 23:
                c = og[4] if d_glow < 5.5 else (fw[4] if d_glow < 7.0 else cd[3])
            elif ny == 24:
                c = og[4] if d_glow < 5.0 else (fw[4] if d_glow < 6.8 else cd[4])
            else:
                c = fw[3] if d_glow < 5.5 else cd[2]
            px(img, nx, ny, c)

    # Front lip of the notch floor shelf & rugged lower split-bark apron (y=26..28)
    hline(img, 8, 23, 26, dw[0])
    for nx in range(9, 23):
        px(img, nx, 27, wd[3] if nx < 15 else dw[3])
        if (nx, 28) in stump_mask:
            px(img, nx, 28, dw[0])
    # Small split checks in front lower apron
    px(img, 12, 27, cd[3])
    px(img, 18, 27, fw[2])

    # 3. Intact honey-colored end grain across the entire top plane (x=4..27, y=2..12, ~37% height)
    top_cx, top_cy = 15.5, 7.2
    top_outer = set()
    top_wood = set()
    for y in range(2, 13):
        for x in range(3, 29):
            d_bark = ((x - top_cx) / 11.8) ** 2 + ((y - top_cy) / 4.8) ** 2
            d_grain = ((x - top_cx) / 10.2) ** 2 + ((y - top_cy) / 3.7) ** 2
            if d_bark <= 1.0:
                top_outer.add((x, y))
            if d_grain <= 1.0:
                top_wood.add((x, y))

    # Outer bark collar rim around top cross-section
    for (x, y) in top_outer - top_wood:
        if (x - 1, y) not in top_outer or (x + 1, y) not in top_outer or (x, y - 1) not in top_outer or (x, y + 1) not in top_outer:
            px(img, x, y, dw[0])
        else:
            px(img, x, y, wd[3] if (x < 17 and y <= 8) else dw[2])

    # Intact honey-colored end grain with concentric growth rings & top-left highlight
    for (x, y) in top_wood:
        rx_n = (x - top_cx) / 10.2
        ry_n = (y - top_cy) / 3.7
        r = math.hypot(rx_n, ry_n)

        # Base honey gradient (bright top-left -> warm golden honey bottom-right)
        light_val = -0.6 * rx_n - 0.8 * ry_n
        if light_val > 0.35:
            base = yl[4]
        elif light_val > -0.05:
            base = og[5] if r < 0.55 else yl[4]
        elif light_val > -0.45:
            base = og[4]
        else:
            base = yl[3]

        # Concentric honey growth rings
        if r < 0.13:
            c = fw[2]  # heart pith
        elif 0.34 <= r <= 0.43 or 0.66 <= r <= 0.75:
            c = yl[2] if light_val > 0.0 else fw[3]
        elif r > 0.90:
            c = cd[4]
        else:
            c = base
        px(img, x, y, c)

    # Subtle radial end-grain fleck while keeping top 100% intact across stump
    px(img, 20, 8, fw[3])
    px(img, 21, 9, fw[3])
    px(img, 11, 5, yl[5])
    px(img, 12, 5, yl[5])

    # Overhanging front underside shadow below the intact top slab into the notch (y=12)
    hline(img, 9, 22, 12, dw[0])

    # 4. Squat amber lantern cradled snugly in the broad front notch (x=11..20, y=13..25)
    # Wire bail handle
    px(img, 14, 14, kr[3])
    px(img, 15, 13, kr[5])
    px(img, 16, 13, kr[4])
    px(img, 17, 14, kr[2])

    # Squat dark-iron vent cap & broad hood (3/4 top-down dome)
    px(img, 13, 14, kr[0])
    px(img, 14, 14, kr[5])
    px(img, 15, 14, kr[4])
    px(img, 16, 14, kr[3])
    px(img, 17, 14, kr[1])
    px(img, 18, 14, kr[0])

    px(img, 12, 15, kr[0])
    px(img, 13, 15, kr[5])
    px(img, 14, 15, kr[4])
    px(img, 15, 15, kr[3])
    px(img, 16, 15, kr[3])
    px(img, 17, 15, kr[2])
    px(img, 18, 15, kr[1])
    px(img, 19, 15, kr[0])

    px(img, 11, 16, kr[0])
    px(img, 12, 16, kr[4])
    px(img, 13, 16, kr[5])
    px(img, 14, 16, kr[4])
    px(img, 15, 16, kr[3])
    px(img, 16, 16, kr[2])
    px(img, 17, 16, kr[2])
    px(img, 18, 16, kr[1])
    px(img, 19, 16, kr[1])
    px(img, 20, 16, kr[0])

    # Squat bulbous glowing amber glass globe (x=11..20, y=17..22)
    # y=17 upper neck under hood brim
    px(img, 12, 17, og[0])
    px(img, 13, 17, og[2])
    hline(img, 14, 17, 17, og[3])
    px(img, 18, 17, og[2])
    px(img, 19, 17, og[0])

    # y=18..21 wide squat amber globe belly + outer wire guards at x=11, 20
    globe_rows = {
        18: [kr[0], wh[6], yl[4], yl[4], og[4], og[4], og[3], og[2], kr[0]],
        19: [kr[0], og[4], yl[4], wh[6], yl[5], yl[4], og[4], og[3], kr[0]],
        20: [kr[0], og[4], yl[4], yl[5], yl[5], yl[4], og[4], og[2], kr[0]],
        21: [kr[0], og[3], og[4], yl[4], og[3], og[4], og[3], og[2], kr[0]],
    }
    for gy, cols in globe_rows.items():
        # cols spans x=11..19; add symmetry/width across x=11..20 (10px squat width)
        px(img, 11, gy, kr[0])
        px(img, 12, gy, cols[1])
        px(img, 13, gy, cols[2])
        px(img, 14, gy, cols[3])
        px(img, 15, gy, cols[4])
        px(img, 16, gy, cols[4] if gy in (19, 20) else cols[5])
        px(img, 17, gy, cols[5])
        px(img, 18, gy, cols[6])
        px(img, 19, gy, cols[7])
        px(img, 20, gy, kr[0])
    # Crisp glass specular glint at top-left of globe & hot flame center
    px(img, 13, 18, wh[6])
    px(img, 15, 19, wh[6])
    px(img, 16, 19, yl[5])
    px(img, 15, 21, og[2])  # burner wick tip

    # Squat dark-iron oil font base sitting in the notch cradle (x=12..19, y=22..25)
    px(img, 12, 22, kr[0])
    px(img, 13, 22, og[3])
    hline(img, 14, 17, 22, og[4])
    px(img, 18, 22, og[2])
    px(img, 19, 22, kr[0])

    px(img, 12, 23, kr[0])
    px(img, 13, 23, kr[5])
    px(img, 14, 23, kr[4])
    px(img, 15, 23, kr[3])
    px(img, 16, 23, kr[3])
    px(img, 17, 23, kr[2])
    px(img, 18, 23, kr[1])
    px(img, 19, 23, kr[0])

    px(img, 12, 24, kr[0])
    px(img, 13, 24, kr[3])
    px(img, 14, 24, kr[3])
    px(img, 15, 24, kr[2])
    px(img, 16, 24, kr[2])
    px(img, 17, 24, kr[1])
    px(img, 18, 24, kr[1])
    px(img, 19, 24, kr[0])

    hline(img, 13, 18, 25, kr[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-pole-sleeve", (32, 16), draw_pole_sleeve()),
        ("fa-camp-rocking-washbasin", (48, 32), draw_rocking_washbasin()),
        ("fa-camp-stump-lantern", (32, 32), draw_stump_lantern()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()