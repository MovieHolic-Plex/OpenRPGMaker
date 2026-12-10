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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def fill_ellipse_mask(w, h, cx, cy, rx, ry):
    mask = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))
    return mask


def is_border(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_bathysphere():
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    copper = PAL["orange"]
    steel = PAL["steel"]
    blue = PAL["blue"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    # 1. Opaque soft contact shadow beneath skids and craft belly
    for y in range(39, 47):
        for x in range(5, 43):
            dl = ((x - 11.5) / 6.5) ** 2 + ((y - 43.5) / 3.0) ** 2
            dr = ((x - 35.5) / 6.5) ** 2 + ((y - 43.5) / 3.0) ** 2
            dm = ((x - 23.5) / 13.5) ** 2 + ((y - 42.0) / 3.2) ** 2
            d = min(dl, dr, dm)
            if d <= 0.55:
                put(px, w, h, x, y, asphalt[0])
            elif d <= 1.0:
                put(px, w, h, x, y, asphalt[1])

    # 2. Horizontal cross-beams connecting the two flat skids under the sphere
    draw.rectangle([15, 36, 32, 41], fill=wood[1], outline=wood[0])
    for x in range(16, 32):
        put(px, w, h, x, 37, wood[3] if x < 24 else wood[2])
        put(px, w, h, x, 38, wood[2] if x < 24 else wood[1])

    # 3. Two flat timber skids in 3/4 top-down view (visible flat top plane + front face)
    skids = [(7, 16, True), (31, 40, False)]
    for x0, x1, is_left in skids:
        # Flat top plane (y = 32..41)
        for y in range(32, 42):
            for x in range(x0, x1 + 1):
                if y == 32 or x == x0 or x == x1:
                    put(px, w, h, x, y, wood[0])
                elif y == 41:
                    # Front top bevel highlight
                    put(px, w, h, x, y, wood[6] if (is_left and x < x0 + 6) else wood[5])
                else:
                    base = wood[5] if is_left else wood[4]
                    if x == x0 + 1:
                        base = wood[6] if is_left else wood[5]
                    elif x >= x1 - 2:
                        base = wood[3] if is_left else wood[2]
                    # Subtle wood plank grain
                    if (x == x0 + 4 and y % 3 != 0) or (x == x0 + 7 and y % 4 == 1):
                        base = wood[3] if is_left else wood[2]
                    # Shadow from sphere resting on middle-back of skid
                    if y <= 38 and ((is_left and x >= x0 + 4) or (not is_left and x <= x1 - 4)):
                        base = wood[2] if y <= 36 else wood[3]
                    put(px, w, h, x, y, base)

        # Front vertical thickness face of flat skid (y = 42..44)
        for y in range(42, 45):
            for x in range(x0, x1 + 1):
                if y == 44 or x == x0 or x == x1:
                    put(px, w, h, x, y, wood[0])
                else:
                    c = wood[3] if (is_left and x < x0 + 5) else wood[2]
                    if x >= x1 - 2:
                        c = wood[1]
                    put(px, w, h, x, y, c)

        # Steel toe bracket on front center of each skid
        bx0, bx1 = x0 + 3, x1 - 3
        for y in range(40, 45):
            for x in range(bx0, bx1 + 1):
                if x == bx0 or x == bx1 or y == 40 or y == 44:
                    put(px, w, h, x, y, steel[0])
                elif y == 41:
                    put(px, w, h, x, y, steel[5])
                else:
                    put(px, w, h, x, y, steel[3] if y == 42 else steel[2])

    # Forged steel cradle chocks strapping sphere onto skids
    for cx0, cx1, is_left in [(12, 17, True), (30, 35, False)]:
        for y in range(35, 41):
            for x in range(cx0, cx1 + 1):
                if x == cx0 or x == cx1 or y == 35 or y == 40:
                    put(px, w, h, x, y, steel[0])
                else:
                    put(px, w, h, x, y, steel[4] if (is_left and x < cx0 + 3) else steel[2])

    # 4. Spherical copper diving craft body
    scx, scy = 23.5, 23.5
    srx, sry = 17.2, 16.6
    sphere_mask = fill_ellipse_mask(w, h, scx, scy, srx, sry)

    lx, ly, lz = -0.48, -0.56, 0.67
    for (x, y) in sphere_mask:
        if is_border(sphere_mask, x, y):
            put(px, w, h, x, y, copper[0])
            continue
        nx = (x - scx) / srx
        ny = (y - scy) / sry
        nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
        dot = nx * lx + ny * ly + nz * lz

        if dot > 0.87:
            col = copper[5]
        elif dot > 0.64:
            col = copper[4]
        elif dot > 0.34:
            col = copper[3]
        elif dot > 0.04:
            col = copper[2]
        else:
            col = copper[1]
        put(px, w, h, x, y, col)

    # Riveted 3/4 copper barrel/boiler seam bands & meridians
    for (x, y) in sorted(sphere_mask):
        if is_border(sphere_mask, x, y):
            continue
        nx = (x - scx) / srx
        # Upper and lower 3/4 curved latitude bands
        u_band = round(14.5 + 3.0 * math.sqrt(max(0.0, 1.0 - nx * nx)))
        l_band = round(31.2 + 2.8 * math.sqrt(max(0.0, 1.0 - nx * nx)))

        if y == u_band or y == l_band:
            put(px, w, h, x, y, copper[1] if x < 26 else copper[0])
        elif y == u_band + 1 or y == l_band + 1:
            put(px, w, h, x, y, copper[4] if x < 22 else (copper[3] if x < 31 else copper[2]))

        # Rivets along latitude bands
        if y == u_band - 1 and x % 4 == 1 and 10 <= x <= 37:
            put(px, w, h, x, y, copper[5] if x < 25 else copper[3])
        if y == l_band + 2 and x % 4 == 1 and 12 <= x <= 35:
            put(px, w, h, x, y, copper[4] if x < 24 else copper[2])

    # Curved vertical meridian stave seams on left and right flanks
    for lon_deg in (-52, 52):
        lon = math.radians(lon_deg)
        for lat_i in range(-28, 36):
            lat = math.radians(lat_i * 1.8)
            mx = round(scx + srx * math.cos(lat) * math.sin(lon))
            my = round(scy - sry * math.sin(lat) * 0.88 + sry * 0.22 * math.cos(lat) * math.cos(lon))
            if (mx, my) in sphere_mask and not is_border(sphere_mask, mx, my) and 13 <= my <= 35:
                put(px, w, h, mx, my, copper[1] if lon_deg < 0 else copper[0])
                if lon_deg < 0 and (mx + 1, my) in sphere_mask and not is_border(sphere_mask, mx + 1, my):
                    put(px, w, h, mx + 1, my, copper[4] if my < 26 else copper[3])

    # 5. Top hatch collar on upper horizontal plane (reinforcing 3/4 top-down view)
    hcx, hcy = 23.5, 11.2
    hrx, hry = 8.4, 3.6
    hatch_mask = fill_ellipse_mask(w, h, hcx, hcy, hrx, hry)
    # Small shadow under front rim of top hatch
    for x in range(16, 32):
        hy = round(hcy + hry * math.sqrt(max(0.0, 1.0 - ((x - hcx) / hrx) ** 2))) + 1
        if (x, hy) in sphere_mask and not is_border(sphere_mask, x, hy):
            put(px, w, h, x, hy, copper[1] if x < 25 else copper[0])

    for (x, y) in hatch_mask:
        if is_border(hatch_mask, x, y):
            put(px, w, h, x, y, steel[0])
        else:
            if y <= 10:
                c = steel[5] if x < 23 else steel[4]
            elif y <= 12:
                c = steel[4] if x < 24 else steel[3]
            else:
                c = steel[3] if x < 22 else steel[2]
            put(px, w, h, x, y, c)

    for bx in (17, 20, 27, 30):
        put(px, w, h, bx, 12, steel[6] if bx < 24 else steel[4])

    # 6. Stout forged steel lifting loop on top (y = 1..11)
    # Bolted pad-eye base anchored to hatch top
    for y in range(9, 12):
        for x in range(19, 29):
            if y == 11 or x == 19 or x == 28:
                put(px, w, h, x, y, steel[0])
            else:
                put(px, w, h, x, y, steel[5] if x < 24 else steel[3])

    # Thick U-ring lifting loop with open hole at x = 22..25, y = 4..7
    loop_pixels = set()
    for y in range(1, 10):
        for x in range(19, 29):
            if y == 1 and (x <= 20 or x >= 27):
                continue
            if y == 2 and (x == 19 or x == 28):
                continue
            if 22 <= x <= 25 and 4 <= y <= 7:
                continue
            loop_pixels.add((x, y))

    for (x, y) in loop_pixels:
        if is_border(loop_pixels, x, y) and y < 9:
            put(px, w, h, x, y, steel[0])
        elif x in (19, 28):
            put(px, w, h, x, y, steel[0])
        else:
            if y == 2:
                put(px, w, h, x, y, steel[6] if x <= 24 else steel[5])
            elif x == 20:
                put(px, w, h, x, y, steel[6] if y <= 5 else steel[5])
            elif x == 27:
                put(px, w, h, x, y, steel[3] if y <= 5 else steel[2])
            else:
                put(px, w, h, x, y, steel[4])

    # 7. Broad blue porthole set into the front hemisphere
    pcx, pcy = 23.5, 25.0
    prx, pry = 8.4, 8.0
    # Cast shadow of protruding porthole bezel onto copper hull
    shadow_bezel = fill_ellipse_mask(w, h, pcx + 1.1, pcy + 1.4, prx, pry)
    for (x, y) in shadow_bezel:
        if (x, y) in sphere_mask and not is_border(sphere_mask, x, y):
            put(px, w, h, x, y, copper[0] if x > 24 else copper[1])

    bezel_mask = fill_ellipse_mask(w, h, pcx, pcy, prx, pry)
    glass_mask = fill_ellipse_mask(w, h, pcx, pcy, 5.6, 5.3)

    # Heavy bolted steel bezel
    for (x, y) in bezel_mask:
        if (x, y) in glass_mask:
            continue
        if is_border(bezel_mask, x, y):
            put(px, w, h, x, y, steel[0])
        else:
            ang = math.atan2(y - pcy, x - pcx)
            # Top-left bright bevel, bottom-right shaded bevel
            lit = -math.cos(ang) * 0.65 - math.sin(ang) * 0.75
            if lit > 0.55:
                c = steel[6]
            elif lit > 0.15:
                c = steel[5]
            elif lit > -0.25:
                c = steel[4]
            elif lit > -0.60:
                c = steel[3]
            else:
                c = steel[2]
            put(px, w, h, x, y, c)

    # 8 bezel bolts around the porthole rim
    for i in range(8):
        a = i * (math.pi / 4.0)
        bx = round(pcx + 6.9 * math.cos(a))
        by = round(pcy + 6.6 * math.sin(a))
        put(px, w, h, bx, by, steel[6] if (bx < 24 and by < 26) else steel[1])
        if bx + 1 < w and by + 1 < h and (bx + 1, by) in bezel_mask and (bx + 1, by) not in glass_mask:
            if bx < 24 and by < 26:
                put(px, w, h, bx, by + 1, steel[2])

    # Broad convex blue glass window
    for (x, y) in glass_mask:
        if is_border(glass_mask, x, y):
            put(px, w, h, x, y, blue[0])
            continue
        # Recessed top-left inner shadow under bezel lip
        if (x - 1, y) not in glass_mask or (x, y - 1) not in glass_mask:
            if x < 25 and y < 26:
                put(px, w, h, x, y, blue[1])
                continue
        dx = (x - pcx) / 5.6
        dy = (y - pcy) / 5.3
        # Deep ocean interior gradient + lower-right internal water bounce
        v = dx * 0.5 + dy * 0.6
        if v < -0.25:
            col = blue[2]
        elif v < 0.25:
            col = blue[3]
        else:
            col = blue[4]
        put(px, w, h, x, y, col)

    # Bold curved specular glare on upper-left of convex blue glass + crisp lower-right glint
    glare_pts = [
        (20, 22), (21, 21), (22, 21),
        (20, 23), (21, 22),
    ]
    soft_glare = [(23, 21), (19, 23), (20, 24), (22, 22)]
    for gx, gy in soft_glare:
        if (gx, gy) in glass_mask:
            put(px, w, h, gx, gy, blue[4])
    for gx, gy in glare_pts:
        if (gx, gy) in glass_mask:
            put(px, w, h, gx, gy, blue[5])
    put(px, w, h, 26, 27, blue[5])

    return img


def draw_sea_glass_chunk(px, w, h, cx, cy, rx, ry, teal):
    pts = set()
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    for (x, y) in pts:
        if is_border(pts, x, y):
            put(px, w, h, x, y, teal[0])
        else:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            lit = -dx * 0.6 - dy * 0.7
            if lit > 0.35:
                c = teal[5]
            elif lit > 0.0:
                c = teal[4]
            elif lit > -0.35:
                c = teal[3]
            else:
                c = teal[2]
            put(px, w, h, x, y, c)
    # Ensure at least one bright frosted sea-glass highlight pixel on small pebbles
    hx, hy = int(round(cx - rx * 0.25)), int(round(cy - ry * 0.25))
    if (hx, hy) in pts and not is_border(pts, hx, hy):
        put(px, w, h, hx, hy, teal[5])


def draw_sea_glass_hopper():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    teal = PAL["teal"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under oak feet, bin belly, and spilled ground gems
    for x in range(3, 29):
        if 4 <= x <= 8 or 23 <= x <= 27:
            put(px, w, h, x, 26, asphalt[0])
            put(px, w, h, x, 27, asphalt[1])
        elif 9 <= x <= 22:
            put(px, w, h, x, 24, asphalt[1])
            if 11 <= x <= 20:
                put(px, w, h, x, 25, asphalt[1])
    for x in range(2, 5):
        put(px, w, h, x, 22, asphalt[1])
    for x in range(27, 30):
        put(px, w, h, x, 22, asphalt[1])

    # Contact shadows for the two spilled ground sea-glass pieces
    for x in range(11, 15):
        put(px, w, h, x, 27, asphalt[0])
    for x in range(17, 21):
        put(px, w, h, x, 30, asphalt[0])

    # 2. Sturdy golden oak feet (rear peek-through feet + prominent front corner feet)
    # Rear oak feet peeking out at sides
    for y in range(18, 22):
        for x in range(2, 5):
            if x == 2 or y == 21 or y == 18:
                put(px, w, h, x, y, cedar[0])
            else:
                put(px, w, h, x, y, cedar[4] if x == 3 else cedar[3])
        for x in range(27, 30):
            if x == 29 or y == 21 or y == 18:
                put(px, w, h, x, y, cedar[0])
            else:
                put(px, w, h, x, y, cedar[2] if x == 27 else cedar[1])

    # Front-left oak foot (x = 4..8, y = 21..26) & front-right oak foot (x = 23..27, y = 21..26)
    for fx0, fx1, is_left in [(4, 8, True), (23, 27, False)]:
        for y in range(21, 27):
            for x in range(fx0, fx1 + 1):
                if y == 26 or x == fx0 or x == fx1 or y == 21:
                    put(px, w, h, x, y, cedar[0])
                else:
                    if is_left:
                        if x == fx0 + 1:
                            c = cedar[6] if y <= 23 else cedar[5]
                        elif x == fx0 + 2:
                            c = cedar[5] if y != 24 else cedar[3]
                        else:
                            c = cedar[3]
                    else:
                        if x == fx0 + 1:
                            c = cedar[4]
                        elif x == fx0 + 2:
                            c = cedar[3] if y != 24 else cedar[2]
                        else:
                            c = cedar[2]
                    put(px, w, h, x, y, c)

    # 3. Low trapezoidal hopper bin body
    # Open top plane (y = 3..13): back rim x = 4..27 widening to front rim x = 1..30
    for y in range(3, 14):
        t = (y - 3) / 10.0
        xl = int(round(4 - 3 * t))
        xr = int(round(27 + 3 * t))
        for x in range(xl, xr + 1):
            if y == 3 or y == 13 or x == xl or x == xr:
                put(px, w, h, x, y, wood[0])
            elif y == 4 or y == 12 or x <= xl + 2 or x >= xr - 2:
                # Top wooden rim plane lit from top-left
                if y == 12:
                    c = wood[6] if x < 18 else wood[5]
                elif x <= xl + 2:
                    c = wood[6]
                elif y == 4:
                    c = wood[5] if x < 18 else wood[4]
                else:
                    c = wood[4]
                put(px, w, h, x, y, c)
            else:
                # Deep interior hopper recess
                put(px, w, h, x, y, teal[0] if (x + y) % 2 == 0 else teal[1])

    # Trapezoidal front face (y = 13..22): tapers from x = 1..30 at y=13 to x = 4..27 at y=22
    for y in range(13, 23):
        t = (y - 13) / 9.0
        xl = int(round(1 + 3 * t))
        xr = int(round(30 - 3 * t))
        for x in range(xl, xr + 1):
            if y == 13 or y == 22 or x == xl or x == xr:
                put(px, w, h, x, y, wood[0])
            elif y == 18:
                # Horizontal plank joint seam
                put(px, w, h, x, y, wood[1] if x < 21 else wood[0])
            else:
                if x < 9:
                    c = wood[5] if y != 19 else wood[6]
                elif x < 19:
                    c = wood[4] if y != 19 else wood[5]
                elif x < 25:
                    c = wood[3]
                else:
                    c = wood[2]
                # Subtle wood grain streaks
                if (y == 15 and x in (7, 8, 21, 22)) or (y == 20 and x in (10, 11, 23)):
                    c = wood[3] if x < 16 else wood[1]
                put(px, w, h, x, y, c)

        # Steel corner straps on front trapezoid corners
        if y in (14, 15, 20, 21):
            put(px, w, h, xl + 1, y, steel[5] if y in (14, 20) else steel[3])
            put(px, w, h, xl + 2, y, steel[1])
            put(px, w, h, xr - 1, y, steel[3] if y in (14, 20) else steel[2])
            put(px, w, h, xr - 2, y, steel[1])

    # 4. Chunky turquoise sea glass heaped inside the open top plane
    bed_chunks = [
        # Back row (mounding slightly over back rim)
        (7.5, 6.2, 2.5, 2.0),
        (11.5, 5.5, 2.6, 2.1),
        (15.8, 5.3, 2.8, 2.1),
        (20.2, 5.6, 2.6, 2.1),
        (24.2, 6.3, 2.4, 2.0),
        # Middle row
        (6.2, 8.8, 2.6, 2.1),
        (10.5, 8.4, 2.7, 2.2),
        (15.2, 8.2, 2.8, 2.2),
        (19.8, 8.5, 2.7, 2.2),
        (24.8, 8.9, 2.5, 2.1),
        # Front-inner row right behind rim
        (7.8, 10.6, 2.6, 1.9),
        (12.2, 10.5, 2.5, 1.9),
        (19.2, 10.5, 2.5, 1.9),
        (23.5, 10.6, 2.6, 1.9),
        (15.8, 10.8, 2.7, 2.0),
    ]
    for (cx, cy, rx, ry) in bed_chunks:
        draw_sea_glass_chunk(px, w, h, cx, cy, rx, ry, teal)

    # Re-enforce crisp front rim left and right of the notch (x = 12..19 is notched out)
    for y in (12, 13):
        t = (y - 3) / 10.0
        xl = int(round(4 - 3 * t))
        xr = int(round(27 + 3 * t))
        for x in range(xl, xr + 1):
            if 12 <= x <= 19:
                continue
            if y == 13 or x == xl or x == xr:
                put(px, w, h, x, y, wood[0])
            else:
                put(px, w, h, x, y, wood[6] if x < 12 else wood[5])

    # 5. Cut front discharge notch (x = 12..19, y = 12..18)
    for y in range(12, 19):
        nl = 12 if y <= 14 else 13
        nr = 19 if y <= 14 else 18
        # Left notch thickness cheek (shaded, facing right)
        put(px, w, h, nl - 1, y, wood[0])
        put(px, w, h, nl, y, wood[2] if y < 18 else wood[0])
        # Right notch thickness cheek (lit from top-left, facing left)
        put(px, w, h, nr, y, wood[5] if y < 18 else wood[0])
        put(px, w, h, nr + 1, y, wood[0])
        if y == 18:
            for x in range(nl, nr + 1):
                put(px, w, h, x, y, wood[0])
        elif y == 17:
            for x in range(nl + 1, nr):
                put(px, w, h, x, y, wood[5])
        else:
            for x in range(nl + 1, nr):
                put(px, w, h, x, y, teal[1] if (x + y) % 2 == 0 else teal[2])

    # Cast shadow under the notch-spilling gem on the front wood wall
    for x in range(14, 19):
        put(px, w, h, x, 19, wood[1])

    # 6. Exactly THREE smooth turquoise sea-glass pieces spilling through the front notch
    # Piece 1: Smooth piece actively tipping forward over the front notch sill
    draw_sea_glass_chunk(px, w, h, 15.5, 16.0, 2.7, 2.2, teal)

    # Piece 2: Smooth piece spilled just below-left of the notch on the ground
    draw_sea_glass_chunk(px, w, h, 12.2, 24.5, 2.6, 2.1, teal)

    # Piece 3: Smooth piece spilled just below-right of the notch on the ground
    draw_sea_glass_chunk(px, w, h, 18.5, 27.5, 2.8, 2.1, teal)

    return img


def draw_pelican_statue():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    white = PAL["white"]
    ochre = PAL["yellow"]
    plinth = PAL["tile"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow beneath the stone plinth
    for y in range(44, 47):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.8) ** 2 + ((y - 45.2) / 1.9) ** 2
            if d <= 0.65:
                put(px, w, h, x, y, asphalt[0])
            elif d <= 1.0:
                put(px, w, h, x, y, asphalt[1])

    # 2. Blue stone plinth in strict 3/4 top-down view (y = 26..45)
    # Visible horizontal top plane (y = 26..32, slight 3/4 taper from x=6..25 to x=4..27)
    for y in range(26, 33):
        t = (y - 26) / 6.0
        xl = int(round(6 - 2 * t))
        xr = int(round(25 + 2 * t))
        for x in range(xl, xr + 1):
            if y == 26 or x == xl or x == xr:
                put(px, w, h, x, y, plinth[0])
            elif y == 32:
                # Crisp front-top stone bevel
                put(px, w, h, x, y, plinth[6] if x < 19 else plinth[5])
            else:
                if x < 13:
                    c = plinth[5]
                elif x < 21:
                    c = plinth[4]
                else:
                    c = plinth[3]
                if (x == 9 and y == 28) or (x == 22 and y == 30):
                    c = plinth[3] if x < 15 else plinth[2]
                put(px, w, h, x, y, c)

    # Cast shadow of pelican statue onto the blue plinth top surface
    for y in range(28, 32):
        for x in range(13, 25):
            if ((x - 18.0) / 5.8) ** 2 + ((y - 29.6) / 2.0) ** 2 <= 1.0:
                put(px, w, h, x, y, plinth[2] if x > 21 or y == 31 else plinth[1])

    # Upper cornice molding (y = 33..34, x = 4..27)
    for y in (33, 34):
        for x in range(4, 28):
            if x == 4 or x == 27:
                put(px, w, h, x, y, plinth[0])
            elif y == 33:
                put(px, w, h, x, y, plinth[4] if x < 14 else (plinth[3] if x < 22 else plinth[2]))
            else:
                put(px, w, h, x, y, plinth[2] if x < 19 else plinth[1])

    # Main carved blue stone plinth shaft (y = 35..41, x = 5..26)
    for y in range(35, 42):
        for x in range(5, 27):
            if x == 5 or x == 26:
                put(px, w, h, x, y, plinth[0])
            elif y == 35:
                put(px, w, h, x, y, plinth[1])
            elif y == 41:
                put(px, w, h, x, y, plinth[2] if x < 17 else plinth[1])
            elif 9 <= x <= 22 and 36 <= y <= 40:
                # Carved inset tablet on front face
                if y == 36 or x == 9:
                    put(px, w, h, x, y, plinth[1])
                elif y == 40 or x == 22:
                    put(px, w, h, x, y, plinth[4] if y == 40 and x < 18 else plinth[3])
                else:
                    c = plinth[3] if x < 17 else plinth[2]
                    # Subtle carved harbor wave motif on tablet
                    if y == 38 and x in (12, 13, 16, 17, 20):
                        c = plinth[4]
                    elif y == 39 and x in (14, 15, 18, 19):
                        c = plinth[1]
                    put(px, w, h, x, y, c)
            else:
                # Left & right pilasters
                if x < 9:
                    put(px, w, h, x, y, plinth[4] if x == 6 else plinth[3])
                else:
                    put(px, w, h, x, y, plinth[2] if x == 23 else plinth[1])

    # Stepped lower stone base (y = 42..45, x = 3..28)
    for y in range(42, 46):
        for x in range(3, 29):
            if y == 45:
                if 4 <= x <= 27:
                    put(px, w, h, x, y, plinth[0])
            elif x == 3 or x == 28:
                put(px, w, h, x, y, plinth[0])
            elif y == 42:
                put(px, w, h, x, y, plinth[5] if x < 13 else (plinth[4] if x < 22 else plinth[3]))
            else:
                if x in (11, 20):
                    c = plinth[1]
                elif x < 11:
                    c = plinth[4] if y == 43 else plinth[3]
                elif x < 20:
                    c = plinth[3] if y == 43 else plinth[2]
                else:
                    c = plinth[2] if y == 43 else plinth[1]
                put(px, w, h, x, y, c)

    # 3. Chalk-white carved pelican statue standing on plinth top plane (y = 2..30)
    body_spans = {
        2: [(11, 15)],
        3: [(9, 16)],
        4: [(7, 17)],
        5: [(8, 17)],
        6: [(9, 17)],
        7: [(9, 16)],
        8: [(9, 16)],
        9: [(9, 18)],
        10: [(8, 21)],
        11: [(7, 23)],
        12: [(6, 24)],
        13: [(6, 25)],
        14: [(6, 25)],
        15: [(6, 25)],
        16: [(6, 25)],
        17: [(6, 25)],
        18: [(6, 25)],
        19: [(6, 25)],
        20: [(6, 25)],
        21: [(7, 24)],
        22: [(7, 24)],
        23: [(8, 23)],
        24: [(9, 22)],
        25: [(10, 21)],
        26: [(10, 20)],
        27: [(10, 20)],
        28: [(9, 14), (16, 21)],
        29: [(9, 14), (16, 21)],
        30: [(10, 14), (16, 20)],
    }

    pelican_mask = set()
    for y, segs in body_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                pelican_mask.add((x, y))

    for (x, y) in pelican_mask:
        if is_border(pelican_mask, x, y):
            put(px, w, h, x, y, white[0])
            continue

        # Top planes & top-left illumination on chalk-white stone
        if y <= 4:
            # Crown top plane
            c = white[6] if x <= 14 else white[5]
        elif y <= 8:
            # Head & sculpted curved neck
            if x <= 11:
                c = white[6]
            elif x <= 14:
                c = white[5]
            else:
                c = white[4]
        elif y <= 12:
            # Upper shoulders & top of wings / upper breast
            if x <= 14:
                c = white[6]
            elif x <= 20:
                c = white[5]
            else:
                c = white[4]
        elif y <= 24:
            # Broad carved breast + flanking folded wings
            if x <= 9:
                # Left folded wing (lit from top-left)
                c = white[6] if y <= 16 else white[5]
            elif x == 10 and 14 <= y <= 22:
                # Carved groove separating left wing from puffed breast
                c = white[3]
            elif x == 21 and 14 <= y <= 22:
                # Carved groove separating right wing from breast
                c = white[2]
            elif x >= 22:
                # Shaded right folded wing
                c = white[3] if (y <= 16 and x == 22) else (white[2] if x <= 23 else white[1])
            else:
                # Broad carved breast volume
                lit = -(x - 15.0) * 0.12 - (y - 17.5) * 0.09
                if lit > 0.35:
                    c = white[6]
                elif lit > 0.05:
                    c = white[5]
                elif lit > -0.25:
                    c = white[4]
                elif lit > -0.55:
                    c = white[3]
                else:
                    c = white[2]
        elif y <= 27:
            # Sturdy carved legs & undertail support
            if x in (14, 15):
                c = white[2]
            elif x < 14:
                c = white[4] if x <= 12 else white[3]
            else:
                c = white[3] if x <= 17 else white[2]
        else:
            # Carved webbed feet on top of plinth
            if x in (11, 13, 18, 20) and y == 29:
                c = white[2]
            elif x < 15:
                c = white[5] if x <= 12 else white[4]
            else:
                c = white[4] if x <= 18 else white[3]

        put(px, w, h, x, y, c)

    # Carved feather tiers on left and right folded wings + breast plumage relief
    for wy in (16, 19, 22):
        put(px, w, h, 8, wy, white[3])
        put(px, w, h, 9, wy, white[4])
        put(px, w, h, 22, wy, white[1])
        put(px, w, h, 23, wy, white[1])
    # Subtle carved plumage lines on visible left breast
    put(px, w, h, 11, 19, white[3])
    put(px, w, h, 12, 20, white[3])
    put(px, w, h, 10, 15, white[4])

    # Carved pelican stone eye & brow on head
    put(px, w, h, 13, 4, white[6])
    put(px, w, h, 13, 5, white[0])
    put(px, w, h, 14, 5, white[2])

    # 4. Enormous ochre bill + deep gular pouch angled diagonally down across the carved breast
    # Tuple per row y: (x_pouch_left, x_seam, x_culmen_right)
    bill_rows = {
        6: (15, 15, 17),
        7: (13, 15, 18),
        8: (12, 15, 18),
        9: (12, 16, 19),
        10: (12, 16, 19),
        11: (12, 17, 20),
        12: (12, 17, 20),
        13: (12, 18, 21),
        14: (13, 18, 21),
        15: (13, 19, 21),
        16: (14, 19, 22),
        17: (15, 19, 22),
        18: (16, 20, 22),
        19: (17, 20, 22),
        20: (18, 20, 22),
        21: (19, 20, 22),
        22: (20, 20, 21),
    }

    bill_mask = set()
    for y, (xl, _xs, xr) in bill_rows.items():
        for x in range(xl, xr + 1):
            bill_mask.add((x, y))

    # Crisp cast shadow of the enormous bill onto the chalk-white carved breast
    for (bx, by) in bill_mask:
        for sx, sy in [(bx, by + 1), (bx + 1, by + 1), (bx + 1, by + 2)]:
            if (sx, sy) in pelican_mask and (sx, sy) not in bill_mask and not is_border(pelican_mask, sx, sy):
                if 11 <= sy <= 24:
                    put(px, w, h, sx, sy, white[1] if (sx - bx + sy - by) <= 2 else white[2])

    # Shade enormous ochre bill (top-facing culmen ridge, hooked nail tip, voluminous lower pouch)
    for y, (xl, xs, xr) in bill_rows.items():
        for x in range(xl, xr + 1):
            if is_border(bill_mask, x, y):
                put(px, w, h, x, y, ochre[0])
                continue
            if x > xs:
                # Broad upper mandible plane (facing upward-right in 3/4 top-down view)
                if x == xs + 1 and y <= 20:
                    put(px, w, h, x, y, ochre[5] if y <= 15 else ochre[4])
                else:
                    put(px, w, h, x, y, ochre[4] if y <= 17 else ochre[3])
            elif x == xs:
                # Mandible seam dividing upper bill ridge from gular pouch
                if y <= 8:
                    put(px, w, h, x, y, ochre[4])
                elif y >= 20:
                    # Bright glint on curved hook tip
                    put(px, w, h, x, y, ochre[5])
                else:
                    put(px, w, h, x, y, ochre[1])
            else:
                # Deep sculpted gular throat pouch resting against breast
                if x == xl + 1 and y <= 16:
                    put(px, w, h, x, y, ochre[2] if y >= 14 else ochre[3])
                elif x >= xs - 1:
                    put(px, w, h, x, y, ochre[3] if y <= 15 else ochre[2])
                else:
                    put(px, w, h, x, y, ochre[2] if y <= 15 else ochre[1])

    # Extra crisp highlight on upper culmen spine & hooked nail tip
    for hx, hy in [(16, 7), (17, 8), (17, 9), (18, 10), (18, 11), (19, 12), (21, 20)]:
        if (hx, hy) in bill_mask and not is_border(bill_mask, hx, hy):
            put(px, w, h, hx, hy, ochre[5])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-barrel-bathysphere", (48, 48), draw_bathysphere()),
        ("fa-sea-glass-hopper", (32, 32), draw_sea_glass_hopper()),
        ("fa-harbor-pelican-statue", (32, 48), draw_pelican_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()