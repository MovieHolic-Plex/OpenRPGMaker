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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, col)


def arch_span(cx, rx, y_top, y_base, y):
    if y < y_top or y > y_base:
        return None
    ry = max(1.0, float(y_base - y_top))
    if y >= y_base - 1:
        half = rx
    else:
        ny = max(0.0, (y_base - 1.0 - y) / (ry - 0.35))
        if ny >= 1.0:
            half = rx * 0.25
        else:
            half = rx * math.sqrt(max(0.0, 1.0 - ny * ny))
    x1 = int(math.ceil(cx - half))
    x2 = int(math.floor(cx + half))
    if x1 > x2:
        return None
    return (x1, x2)


def draw_dog_training_tunnel():
    """
    fa-lodge-dog-training-tunnel: 48x32 px.
    A short wicker training tunnel lies on two wooden skids, with three broad
    hoops across its curved top and a dark dog-sized opening at the near end.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    straw = PAL["straw"]
    hoop = PAL["floorwood"]
    dark = PAL["darkwood"]
    steel = PAL["steel"]
    sh_core = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft opaque ground contact shadow under skids & raised tunnel belly
    hline(img, 5, 42, 28, sh_soft)
    hline(img, 4, 43, 29, sh_soft)
    hline(img, 5, 13, 30, sh_soft)
    hline(img, 34, 42, 30, sh_soft)
    rect(img, 6, 28, 13, 29, sh_core)
    rect(img, 34, 28, 41, 29, sh_core)
    hline(img, 14, 33, 28, sh_core)

    # 2. Rear portions of the two wooden skids (left & right timber runners)
    # Left skid rear & flank (x=4..11, y=15..25)
    draw.polygon([(6, 15), (10, 15), (11, 24), (4, 24)], fill=wood[4])
    hline(img, 6, 10, 14, wood[0])
    vline(img, 5, 15, 18, wood[0])
    vline(img, 4, 19, 24, wood[0])
    hline(img, 6, 9, 15, wood[5])
    # Left outer wooden chock block gripping barrel
    rect(img, 3, 19, 8, 24, wood[0])
    rect(img, 4, 20, 7, 21, wood[5])
    rect(img, 4, 22, 7, 23, wood[3])
    put(img, 4, 20, wood[6])

    # Right skid rear & flank (x=36..43, y=15..25)
    draw.polygon([(37, 15), (41, 15), (43, 24), (36, 24)], fill=wood[3])
    hline(img, 37, 41, 14, wood[0])
    vline(img, 42, 15, 18, wood[0])
    vline(img, 43, 19, 24, wood[0])
    hline(img, 38, 41, 15, wood[4])
    # Right outer wooden chock block gripping barrel
    rect(img, 39, 19, 44, 24, wood[0])
    rect(img, 40, 20, 43, 21, wood[4])
    rect(img, 40, 22, 43, 23, wood[2])

    # Wooden cross-sill tying the two skids under the front of the barrel
    rect(img, 11, 26, 36, 27, wood[2])
    hline(img, 12, 24, 26, wood[3])
    hline(img, 11, 36, 28, wood[0])

    # 3. Curved wicker barrel + three broad hoops (back-to-front 3/4 slices)
    cx = 23.5
    slices = [
        # (idx, kind, rx, y_top, y_base, seam_mode)
        (0, "hoop", 13.8, 2, 17, "outline"),
        (1, "hoop", 14.1, 3, 18, "lit"),
        (2, "hoop", 14.4, 4, 18, "body"),
        (3, "wicker", 13.9, 5, 19, "tuck"),
        (4, "wicker", 14.4, 6, 20, "weave"),
        (5, "hoop", 15.6, 7, 21, "seam"),
        (6, "hoop", 15.9, 8, 22, "lit"),
        (7, "hoop", 16.1, 9, 22, "body"),
        (8, "wicker", 15.6, 10, 23, "tuck"),
        (9, "wicker", 16.0, 11, 24, "weave"),
        (10, "hoop", 17.1, 12, 25, "seam"),
        (11, "hoop", 17.4, 13, 26, "lit"),
        (12, "hoop", 17.5, 14, 26, "front"),
    ]

    for s_idx, kind, rx, y_top, y_base, mode in slices:
        ry = max(1.0, float(y_base - y_top))
        for y in range(y_top, y_base + 1):
            sp = arch_span(cx, rx, y_top, y_base, y)
            if sp is None:
                continue
            x1, x2 = sp
            sp_above = arch_span(cx, rx, y_top, y_base, y - 1)
            for x in range(x1, x2 + 1):
                is_outer = (
                    y == y_top
                    or x == x1
                    or x == x2
                    or (sp_above is not None and (x < sp_above[0] or x > sp_above[1]))
                )
                nx = (x - cx) / max(1.0, rx)
                ny = (y_base - y) / ry
                illum = -0.55 * nx + 0.65 * ny

                if kind == "hoop":
                    if mode == "outline" and is_outer:
                        col = hoop[0]
                    elif x == x1 or x == x2 or y == y_base:
                        col = hoop[0]
                    elif mode == "seam" and is_outer:
                        col = hoop[0] if abs(nx) > 0.65 else hoop[1]
                    else:
                        if illum > 0.58:
                            sh = 5 if (mode == "lit" and -0.45 < nx < -0.05) else 4
                        elif illum > 0.28:
                            sh = 4 if mode == "lit" else 3
                        elif illum > -0.05:
                            sh = 2
                        else:
                            sh = 1
                        col = hoop[sh]
                else:
                    if x == x1 or x == x2 or y == y_base:
                        col = straw[0]
                    elif mode == "tuck" and is_outer:
                        col = straw[1] if illum > 0.1 else straw[0]
                    else:
                        weave = ((x // 2) + s_idx + y) % 3
                        if illum > 0.55:
                            sh = 5 if weave == 0 else 4
                        elif illum > 0.25:
                            sh = 4 if weave == 0 else 3
                        elif illum > -0.05:
                            sh = 3 if weave == 0 else 2
                        else:
                            sh = 2 if weave == 0 else 1
                        col = straw[sh]
                put(img, x, y, col)

    # Reinforce crisp top outline of rear hoop & side outlines of all 3 hoops
    sp0 = arch_span(cx, 13.8, 2, 17, 2)
    if sp0:
        hline(img, sp0[0], sp0[1], 2, hoop[0])

    # 4. Near-end wicker arch rim + dark dog-sized opening + interior floor
    # Inner wicker rim inside front hoop (rx=14.4, y=15..26)
    for y in range(15, 27):
        sp = arch_span(cx, 14.3, 15, 26, y)
        if sp is None:
            continue
        x1, x2 = sp
        sp_ab = arch_span(cx, 14.3, 15, 26, y - 1)
        for x in range(x1, x2 + 1):
            is_edge = (
                y == 15
                or x == x1
                or x == x2
                or (sp_ab is not None and (x < sp_ab[0] or x > sp_ab[1]))
            )
            nx = (x - cx) / 14.3
            if is_edge:
                col = hoop[0]
            elif y == 26:
                col = straw[0]
            else:
                weave = (x + y) % 2
                if nx < -0.2:
                    col = straw[4] if weave == 0 else straw[3]
                elif nx < 0.35:
                    col = straw[3] if weave == 0 else straw[2]
                else:
                    col = straw[2] if weave == 0 else straw[1]
            put(img, x, y, col)

    # Dark dog-sized opening (x ~ 14..33, y = 17..25)
    for y in range(17, 26):
        sp = arch_span(cx, 10.6, 17, 25, y)
        if sp is None:
            continue
        x1, x2 = sp
        sp_ab = arch_span(cx, 10.6, 17, 25, y - 1)
        for x in range(x1, x2 + 1):
            is_rim = (
                y == 17
                or x == x1
                or x == x2
                or (sp_ab is not None and (x < sp_ab[0] or x > sp_ab[1]))
            )
            if is_rim:
                col = straw[0] if y == 25 else dark[0]
            elif y <= 21:
                # Deep dark upper cavity
                col = dark[0]
            elif y == 22:
                col = dark[1] if (x > 21 and (x % 3 == 0)) else dark[0]
            elif y == 23:
                # Subtle curved interior wall/rib hint on right side
                col = dark[2] if (x >= 26 and x <= 31) else dark[1]
            elif y == 24:
                # Dimly visible woven tunnel floor receding back
                col = dark[3] if ((x + y) % 2 == 0 and 17 <= x <= 29) else dark[2]
            else:
                # Front floor threshold lip
                col = straw[2] if x < 24 else straw[1]
            put(img, x, y, col)

    # Small iron clamp rivets on front hoop legs
    put(img, 8, 23, steel[5])
    put(img, 9, 23, steel[1])
    put(img, 38, 23, steel[3])
    put(img, 39, 23, steel[1])

    # 5. Forefront projecting toes of the two wooden skids (y=23..29)
    # Left wooden skid front runner (x=4..12, y=23..29)
    rect(img, 4, 24, 12, 28, wood[0])
    hline(img, 5, 11, 29, wood[0])
    # Top 3/4 bevel of left skid toe
    rect(img, 5, 24, 11, 25, wood[5])
    hline(img, 5, 9, 24, wood[6])
    put(img, 4, 23, wood[0])
    hline(img, 5, 10, 23, wood[4])
    put(img, 11, 23, wood[0])
    # Front chamfered timber face of left skid
    rect(img, 5, 26, 8, 28, wood[4])
    rect(img, 9, 26, 11, 28, wood[3])
    hline(img, 6, 10, 27, wood[2])

    # Right wooden skid front runner (x=35..43, y=23..29)
    rect(img, 35, 24, 43, 28, wood[0])
    hline(img, 36, 42, 29, wood[0])
    # Top 3/4 bevel of right skid toe
    rect(img, 36, 24, 42, 25, wood[4])
    hline(img, 36, 39, 24, wood[5])
    put(img, 36, 23, wood[0])
    hline(img, 37, 42, 23, wood[3])
    put(img, 43, 23, wood[0])
    # Front chamfered timber face of right skid (shaded darker on right)
    rect(img, 36, 26, 39, 28, wood[3])
    rect(img, 40, 26, 42, 28, wood[2])
    hline(img, 37, 41, 27, wood[1])

    return img


def draw_ring_loaf_half(img, cx, cy, rx_out, ry_out, rx_in, ry_in, tilt, part, loaf_seed):
    """
    Draws either the 'lower' or 'upper' half of a thick baked biscuit ring loaf
    so a stout center rail can interlock physically through its hole.
    """
    bisc = PAL["floorwood"]
    flour = PAL["cream"]
    dark = PAL["darkwood"]

    y_min = max(0, int(math.floor(cy - ry_out - 4)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry_out + 4)))
    x_min = max(0, int(math.floor(cx - rx_out - 2)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx_out + 2)))

    def in_ring(px, py):
        yc = cy + tilt * (px - cx)
        do = ((px - cx) / rx_out) ** 2 + ((py - yc) / ry_out) ** 2
        if do > 1.0:
            return False
        di = ((px - cx) / rx_in) ** 2 + ((py - yc) / ry_in) ** 2
        return di >= 1.0

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            yc = cy + tilt * (x - cx)
            if part == "lower" and y < yc:
                continue
            if part == "upper" and y > yc + 0.5:
                continue
            if not in_ring(x, y):
                continue

            # Edge detection for crisp baked crust outline
            outer_n = (
                not in_ring(x - 1, y)
                or not in_ring(x + 1, y)
                or not in_ring(x, y - 1)
                or not in_ring(x, y + 1)
            )
            nx = (x - cx) / rx_out
            ny = (yc - y) / ry_out  # +1 at top, -1 at bottom
            di = ((x - cx) / rx_in) ** 2 + ((y - yc) / ry_in) ** 2

            if outer_n:
                # Inner hole rim vs outer biscuit perimeter
                if di < 1.55:
                    # Inner hole wall gets warm toasted crust on lower-right, dark on upper-left
                    col = bisc[1] if (ny < -0.1 and nx > -0.2) else bisc[0]
                else:
                    col = bisc[0]
            else:
                illum = -0.45 * nx + 0.72 * ny
                # Docking pinprick texture on biscuit face
                dock = ((x * 3 + y * 5 + loaf_seed * 7) % 11 == 0) and (di > 1.7)
                if illum > 0.52:
                    if -0.55 < nx < -0.05 and ny > 0.45 and ((x + loaf_seed) % 3 == 0):
                        col = flour[5]
                    else:
                        col = bisc[4] if dock else bisc[5]
                elif illum > 0.18:
                    col = bisc[3] if dock else bisc[4]
                elif illum > -0.20:
                    col = bisc[2] if dock else bisc[3]
                else:
                    col = dark[2] if ny < -0.7 else bisc[2]
            put(img, x, y, col)


def draw_rail_segment(img, y1, y2):
    """Draws the 4px-wide stout wooden rail (x=14..17) from y1 to y2."""
    cedar = PAL["cedar"]
    for y in range(y1, y2 + 1):
        put(img, 14, y, cedar[0])
        put(img, 15, y, cedar[6])
        put(img, 16, y, cedar[5])
        put(img, 17, y, cedar[2])


def draw_biscuit_ring_rack():
    """
    fa-trail-biscuit-ring-rack: 32x32 px.
    Four thick ring loaves stand on edge along a low wooden carrier, with a
    stout rail visible through their centers and the foremost loaf tilted
    against a forked end.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dark = PAL["darkwood"]
    sh_core = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under the low wooden carrier
    hline(img, 4, 27, 29, sh_soft)
    hline(img, 5, 26, 30, sh_soft)
    hline(img, 5, 26, 29, sh_core)
    hline(img, 5, 8, 30, sh_core)
    hline(img, 23, 26, 30, sh_core)

    # 2. Low wooden carrier bed, side ledges, and rear upright support
    # Dark interior trough floor so holes between loaves show deep shadow
    draw.polygon([(6, 9), (25, 9), (27, 26), (4, 26)], fill=dark[0])

    # Rear cross-board & rear rail support post
    rect(img, 6, 7, 25, 10, wood[0])
    hline(img, 7, 24, 8, wood[4])
    hline(img, 7, 24, 9, wood[2])
    rect(img, 13, 2, 18, 7, wood[0])
    rect(img, 14, 3, 17, 6, wood[4])

    # Rear tip of stout rail resting in rear post
    hline(img, 15, 16, 1, cedar[0])
    draw_rail_segment(img, 2, 5)

    # Left & right low wooden carrier side rails (3/4 perspective)
    for y in range(8, 27):
        t = (y - 8) / 18.0
        lx = int(round(5.0 - 2.0 * t))
        rx = int(round(26.0 + 2.0 * t))
        # Left wooden side rail (top plane lit)
        put(img, lx, y, wood[0])
        put(img, lx + 1, y, wood[5] if y < 22 else wood[6])
        put(img, lx + 2, y, wood[4])
        put(img, lx + 3, y, wood[2])
        put(img, lx + 4, y, wood[0])
        # Right wooden side rail (shaded slightly darker)
        put(img, rx - 4, y, wood[0])
        put(img, rx - 3, y, wood[4])
        put(img, rx - 2, y, wood[3])
        put(img, rx - 1, y, wood[2])
        put(img, rx, y, wood[0])

    # 3. Thread Loaves 1, 2, 3 (standing upright on edge) onto the stout rail
    # Physical 3D order per loaf: lower ring -> dark hole recess -> stout rail -> upper ring
    upright_loaves = [
        # (cx, cy, rx_out, ry_out, rx_in, ry_in, rail_y1, rail_y2, seed)
        (15.5, 7.2, 8.8, 5.4, 4.4, 2.5, 4, 8, 1),
        (15.5, 12.2, 9.0, 5.4, 4.4, 2.5, 9, 13, 2),
        (15.5, 17.2, 9.2, 5.4, 4.4, 2.5, 14, 18, 3),
    ]

    for cx, cy, rxo, ryo, rxi, ryi, ry1, ry2, seed in upright_loaves:
        draw_ring_loaf_half(img, cx, cy, rxo, ryo, rxi, ryi, 0.0, "lower", seed)
        # Clear dark inner hole left & right of rail so rail reads unmistakably
        hy1 = int(round(cy - 1.8))
        hy2 = int(round(cy + 0.5))
        rect(img, 11, hy1, 13, hy2, dark[0])
        rect(img, 18, hy1, 20, hy2, dark[0])
        draw_rail_segment(img, ry1, ry2)
        draw_ring_loaf_half(img, cx, cy, rxo, ryo, rxi, ryi, 0.0, "upper", seed)

    # 4. Loaf 4: Foremost loaf tilted against the forked front end
    # Reclined & tilted sideways (tilt=0.16) so its broad donut face and large hole open to viewer
    draw_ring_loaf_half(img, 15.5, 22.2, 9.6, 5.3, 4.5, 2.4, 0.16, "lower", 4)
    # Deep shadow inside Loaf 4's wide center hole around the stout rail
    for hy in range(20, 24):
        for hx in range(11, 21):
            if hx < 14 or hx > 17:
                yc = 22.2 + 0.16 * (hx - 15.5)
                if ((hx - 15.5) / 4.2) ** 2 + ((hy - yc) / 2.1) ** 2 <= 1.0:
                    put(img, hx, hy, dark[0])
    # Stout rail emerging straight through Loaf 4's center hole into the front fork
    draw_rail_segment(img, 19, 25)
    draw_ring_loaf_half(img, 15.5, 22.2, 9.6, 5.3, 4.5, 2.4, 0.16, "upper", 4)

    # 5. Front carrier apron beam, corner feet, and forked wooden front end
    # Front horizontal carrier beam (x=3..28, y=26..28) + corner feet
    rect(img, 3, 26, 28, 28, wood[0])
    hline(img, 4, 27, 26, wood[5])
    hline(img, 4, 15, 27, wood[3])
    hline(img, 16, 27, 27, wood[2])
    # Left & right stubby corner feet
    rect(img, 4, 28, 8, 29, wood[0])
    hline(img, 5, 7, 28, wood[3])
    rect(img, 23, 28, 27, 29, wood[0])
    hline(img, 24, 26, 28, wood[2])

    # Forked wooden front end (stout Y-shaped fork cradling rail & tilted foremost loaf)
    # Fork stem rising from front beam
    rect(img, 12, 25, 19, 28, wood[0])
    rect(img, 13, 26, 15, 27, wood[4])
    rect(img, 16, 26, 18, 27, wood[3])

    # Left fork horn (rises up-left from notch x=13,y=25 to tip x=9..11,y=20)
    left_fork = [
        (9, 20, 11),
        (9, 21, 12),
        (10, 22, 12),
        (10, 23, 13),
        (11, 24, 13),
        (12, 25, 14),
    ]
    for x1, fy, x2 in left_fork:
        put(img, x1, fy, wood[0])
        put(img, x2, fy, wood[0])
        for fx in range(x1 + 1, x2):
            put(img, fx, fy, wood[6] if fy <= 21 else wood[5])
    hline(img, 9, 11, 19, wood[0])

    # Right fork horn (rises up-right from notch x=17,y=25 to tip x=20..22,y=21)
    right_fork = [
        (20, 21, 22),
        (19, 22, 22),
        (19, 23, 21),
        (18, 24, 21),
        (17, 25, 19),
    ]
    for x1, fy, x2 in right_fork:
        put(img, x1, fy, wood[0])
        put(img, x2, fy, wood[0])
        for fx in range(x1 + 1, x2):
            put(img, fx, fy, wood[4] if fy <= 22 else wood[3])
    hline(img, 20, 22, 20, wood[0])

    # Front end-grain cap of the stout rail resting snugly inside the Y-fork saddle
    hline(img, 14, 17, 23, cedar[5])
    put(img, 14, 23, cedar[0])
    put(img, 17, 23, cedar[0])
    put(img, 14, 24, cedar[0])
    put(img, 15, 24, cedar[6])
    put(img, 16, 24, cedar[4])
    put(img, 17, 24, cedar[0])
    hline(img, 14, 17, 25, cedar[0])

    return img


def draw_acorn_bin():
    """
    fa-lodge-acorn-bin: 32x32 px.
    A wide brown feed bin shaped like an acorn cap rests on its blunt stem foot,
    with an open oval mouth and three overlapping rows of carved wooden scales.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    cha = PAL["cha"]
    dark = PAL["darkwood"]
    sh_core = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    cx = 15.5

    # 1. Soft opaque contact shadow on the ground around the blunt stem foot
    for y in range(27, 31):
        for x in range(6, 26):
            d = ((x - cx) / 9.2) ** 2 + ((y - 28.8) / 1.8) ** 2
            if d <= 0.55:
                put(img, x, y, sh_core)
            elif d <= 1.0:
                put(img, x, y, sh_soft)

    # 2. Blunt stem foot at bottom center (x=11..20, y=24..29)
    for y in range(24, 30):
        x1, x2 = (12, 19) if y == 29 else (11, 20)
        for x in range(x1, x2 + 1):
            if y == 29 or x == x1 or x == x2:
                col = dark[0]
            elif y <= 26:
                # Cast shadow directly beneath overhanging scale bowl
                col = dark[2] if x < 15 else dark[1]
            else:
                # Cylindrical top-left lit stem shading
                if x <= 13:
                    col = wood[4]
                elif x <= 15:
                    col = wood[5]
                elif x <= 17:
                    col = wood[3]
                else:
                    col = dark[2]
            put(img, x, y, col)

    # 3. Acorn-cap bowl profile helper (y=8..25)
    def bowl_half_width(y):
        if y < 8 or y > 25:
            return -1.0
        if y <= 12:
            return 13.5
        t = (y - 12.0) / 13.0  # 0 at y=12, 1 at y=25
        # Plump rounded acorn-cap curve tapering into blunt stem at y=25
        return 4.8 + 8.7 * math.sqrt(max(0.0, 1.0 - (t ** 1.65)))

    def bowl_span(y):
        hw = bowl_half_width(y)
        if hw < 0:
            return None
        return (int(math.ceil(cx - hw)), int(math.floor(cx + hw)))

    # 3/4 vertical perspective droop across the curved front of the bowl
    def row_curve(x):
        nx = max(-1.0, min(1.0, (x - cx) / 13.5))
        return 3.0 * math.sqrt(max(0.0, 1.0 - nx * nx))

    # Pre-fill bowl silhouette interior with dark wood base
    for y in range(8, 26):
        sp = bowl_span(y)
        if sp:
            hline(img, sp[0], sp[1], y, wood[0])

    # Draw 3 overlapping rows of carved wooden scales from bottom (Row 3) up to top (Row 1)
    # Each row is staggered by half a scale width so pointed scale tips overlap lower seams.
    scale_period = 5.6
    rows = [
        # (row_idx, y_top_base, y_tip_base, phase_x)
        (3, 17.5, 22.8, 1.7),
        (2, 13.5, 19.0, 4.5),
        (1, 9.5, 15.2, 1.7),
    ]

    for row_idx, y_top_b, y_tip_b, phase in rows:
        for x in range(2, 30):
            c_drop = row_curve(x)
            # Local position within a carved scale [-0.5, +0.5]
            u = ((x - phase) / scale_period) % 1.0
            dx = u - 0.5  # -0.5 left cleft, 0.0 center ridge/tip, +0.5 right cleft
            # Pointed shield/scallop tip profile (2.2px drop at scale center)
            tip_ext = 2.2 * (1.0 - min(1.0, abs(dx) * 2.0) ** 1.15)
            y_top_row = int(round(y_top_b + c_drop * 0.85))
            y_bot_row = int(round(y_tip_b + c_drop + tip_ext))

            for y in range(y_top_row, y_bot_row + 1):
                sp = bowl_span(y)
                if sp is None or x < sp[0] or x > sp[1]:
                    continue
                sp_below = bowl_span(y + 1)
                is_bowl_outer = (
                    x == sp[0]
                    or x == sp[1]
                    or (y == 25)
                    or (sp_below is not None and (x < sp_below[0] or x > sp_below[1]))
                )

                is_scale_bottom = (y == y_bot_row)
                is_cleft = (abs(dx) > 0.38 and y >= y_bot_row - 1)

                if is_bowl_outer or is_scale_bottom or is_cleft:
                    col = wood[0]
                else:
                    # Global bowl normal + local faceted scale normal (top-left light)
                    nx_bowl = (x - cx) / 13.5
                    ny_bowl = (18.0 - y) / 10.0
                    # Left facet of each carved scale catches top-left light; right facet turns away
                    local_facet = -0.28 if dx > 0.05 else (0.28 if dx < -0.05 else 0.12)
                    illum = -0.58 * nx_bowl + 0.22 * ny_bowl + local_facet

                    # Overhang shadow directly beneath the upper scale row or rim
                    is_tuck = (row_idx > 1 and y <= y_top_row + 1)
                    is_rim_highlight = (y == y_bot_row - 1 and dx <= 0.05)

                    if is_tuck:
                        col = wood[2] if nx_bowl < 0.1 else wood[1]
                    elif illum > 0.52:
                        col = cha[6] if is_rim_highlight else cha[5]
                    elif illum > 0.24:
                        col = cha[5] if is_rim_highlight else cha[4]
                    elif illum > -0.04:
                        col = cha[4] if is_rim_highlight else cha[3]
                    elif illum > -0.32:
                        col = wood[3]
                    else:
                        col = wood[2] if y < y_bot_row - 1 else wood[1]
                put(img, x, y, col)

    # Ensure entire outer bowl contour has an unbroken dark wood[0] pixel outline
    for y in range(8, 26):
        sp = bowl_span(y)
        if sp:
            put(img, sp[0], y, wood[0])
            put(img, sp[1], y, wood[0])
            sp_next = bowl_span(y + 1)
            if sp_next:
                for x in range(sp[0], sp_next[0]):
                    put(img, x, y, wood[0])
                for x in range(sp_next[1] + 1, sp[1] + 1):
                    put(img, x, y, wood[0])

    # 4. Thick wooden top rim & open hollow oval mouth (y=2..13, ~41% top plane)
    rim_cy = 7.5
    rim_rx = 13.5
    rim_ry = 5.4
    mouth_cy = 7.3
    mouth_rx = 10.2
    mouth_ry = 3.5

    def in_ellipse(px, py, ecx, ecy, erx, ery):
        return ((px - ecx) / erx) ** 2 + ((py - ecy) / ery) ** 2 <= 1.0

    for y in range(2, 14):
        for x in range(2, 30):
            if not in_ellipse(x, y, cx, rim_cy, rim_rx, rim_ry):
                continue

            if in_ellipse(x, y, cx, mouth_cy, mouth_rx, mouth_ry):
                # Inside the open oval mouth
                mouth_edge = (
                    not in_ellipse(x - 1, y, cx, mouth_cy, mouth_rx, mouth_ry)
                    or not in_ellipse(x + 1, y, cx, mouth_cy, mouth_rx, mouth_ry)
                    or not in_ellipse(x, y - 1, cx, mouth_cy, mouth_rx, mouth_ry)
                    or not in_ellipse(x, y + 1, cx, mouth_cy, mouth_rx, mouth_ry)
                )
                mnx = (x - cx) / mouth_rx
                mny = (y - mouth_cy) / mouth_ry  # -1 back/top, +1 front/bottom
                if mouth_edge:
                    # Sharp dark inner lip at back/left, warm inner lip at front
                    col = wood[1] if mny > 0.55 else dark[0]
                else:
                    # Concave bowl interior lighting: top-left rim casts deep shadow inside top-left,
                    # while diagonal sunlight grazes the far bottom-right curved interior staves
                    in_light = 0.55 * mnx + 0.45 * mny
                    stave_line = ((x - 3) % 4 == 0)
                    if in_light < -0.15:
                        col = dark[0]
                    elif in_light < 0.25:
                        col = dark[0] if stave_line else dark[1]
                    elif in_light < 0.58:
                        col = dark[1] if stave_line else dark[2]
                    else:
                        col = dark[2] if stave_line else dark[3]
                put(img, x, y, col)
            else:
                # Thick carved wooden rim framing the mouth
                rim_outer = (
                    not in_ellipse(x - 1, y, cx, rim_cy, rim_rx, rim_ry)
                    or not in_ellipse(x + 1, y, cx, rim_cy, rim_rx, rim_ry)
                    or not in_ellipse(x, y - 1, cx, rim_cy, rim_rx, rim_ry)
                    or not in_ellipse(x, y + 1, cx, rim_cy, rim_rx, rim_ry)
                )
                rnx = (x - cx) / rim_rx
                rny = (rim_cy - y) / rim_ry  # +1 back/top, -1 front/bottom
                if rim_outer:
                    # Front lip overhanging Row 1 scales gets crisp dark outline
                    col = wood[0]
                else:
                    rillum = -0.55 * rnx + 0.48 * rny
                    if rillum > 0.48:
                        col = cha[7] if (-0.65 < rnx < -0.25 and rny > 0.25) else cha[6]
                    elif rillum > 0.12:
                        col = cha[5]
                    elif rillum > -0.25:
                        col = cha[4]
                    else:
                        col = wood[3]
                put(img, x, y, col)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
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
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-dog-training-tunnel", (48, 32), draw_dog_training_tunnel()),
        ("fa-trail-biscuit-ring-rack", (32, 32), draw_biscuit_ring_rack()),
        ("fa-lodge-acorn-bin", (32, 32), draw_acorn_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()