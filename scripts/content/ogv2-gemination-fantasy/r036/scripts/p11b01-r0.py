import sys
import os
import math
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def draw_wheel(img, cx, cy, r_x, r_y, is_back=False):
    wd = PAL["wood"]
    st = PAL["steel"]
    for dy in range(-r_y, r_y + 1):
        for dx in range(-r_x, r_x + 1):
            dist = (dx * dx) / (r_x * r_x + 0.2) + (dy * dy) / (r_y * r_y + 0.2)
            if dist <= 1.0:
                if dist >= 0.72:
                    # Iron rim / dark wood outer edge
                    if dx < 0 and dy < 0 and not is_back:
                        put(img, cx + dx, cy + dy, st[2])
                    else:
                        put(img, cx + dx, cy + dy, wd[0])
                elif dist >= 0.45:
                    # Wooden felloe
                    c = wd[2] if is_back else (wd[4] if (dx + dy < 0) else wd[3])
                    put(img, cx + dx, cy + dy, c)
                elif dist <= 0.16:
                    # Iron hub
                    put(img, cx + dx, cy + dy, st[1] if is_back else st[3])
                else:
                    # Spokes (+ and x directions)
                    if abs(dx) <= 0 or abs(dy) <= 0 or abs(abs(dx) - abs(dy)) <= 0:
                        put(img, cx + dx, cy + dy, wd[1] if is_back else wd[3])
    if not is_back:
        put(img, cx, cy, st[5])
        put(img, cx + 1, cy, st[2])


def make_bellows_cart():
    # 48x32: Big pleated red leather bellows (two flat wooden boards with accordion pleats between + short brass nozzle)
    # lying on a small two-wheeled oak handcart in 3/4 top-down perspective.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pave = PAL["pavement"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    dwd = PAL["darkwood"]
    yel = PAL["yellow"]
    red = PAL["red"]
    mapl = PAL["maple"]
    st = PAL["steel"]

    # 1. Soft opaque contact shadow on ground
    draw.ellipse([7, 26, 44, 30], fill=pave[1])
    draw.ellipse([10, 27, 41, 29], fill=ink[1])
    draw.ellipse([3, 24, 11, 27], fill=pave[0])

    # 2. Back wheel (partially visible behind cart bed, upper-left/mid)
    draw_wheel(img, 18, 20, 5, 4, is_back=True)

    # 3. Support leg / front prop under cart nose (left) and rear rest (right)
    # Left front prop leg
    vline(img, 11, 22, 27, wd[0])
    vline(img, 12, 22, 27, wd[3])
    vline(img, 13, 22, 27, wd[1])
    hline(img, 10, 14, 27, wd[0])

    # 4. Two-wheeled oak handcart bed & handles (3/4 top-down parallelogram)
    # Cart bed top plane: y from 17 to 21, x from 9 to 38, slight 3/4 perspective shift
    for y in range(17, 22):
        shift = (y - 17) // 2
        x_left = 9 + shift
        x_right = 37 + shift
        for x in range(x_left, x_right + 1):
            if y == 17 or x == x_left or x == x_right:
                put(img, x, y, wd[0])
            else:
                # Plank slats
                plank = wd[5] if (y in (18, 20)) else wd[4]
                if (x + y * 3) % 7 == 0:
                    plank = wd[3]
                put(img, x, y, plank)

    # Cart front/side skirt board (thickness y=22..24)
    for y in range(22, 25):
        x_left = 11
        x_right = 39
        for x in range(x_left, x_right + 1):
            if y == 24 or x == x_left or x == x_right:
                put(img, x, y, wd[0])
            elif y == 22:
                put(img, x, y, wd[4])
            else:
                put(img, x, y, wd[2] if x > 28 else wd[3])

    # Iron corner brackets on cart bed
    for bx in (12, 37):
        vline(img, bx, 22, 23, st[2])
        put(img, bx, 22, st[4])

    # Cart push-handles projecting right (two shafts in 3/4 view: back shaft higher, front shaft lower)
    # Back handle shaft
    hline(img, 36, 45, 16, wd[0])
    hline(img, 36, 45, 17, wd[5])
    hline(img, 36, 45, 18, wd[2])
    put(img, 46, 17, wd[0])
    # Crossbar connecting handles
    vline(img, 43, 17, 21, wd[3])
    vline(img, 44, 17, 21, wd[0])
    # Front handle shaft
    hline(img, 38, 46, 20, wd[0])
    hline(img, 38, 46, 21, wd[5])
    hline(img, 38, 46, 22, wd[3])
    hline(img, 38, 46, 23, wd[0])
    put(img, 47, 21, wd[0])
    put(img, 47, 22, wd[0])

    # 5. Bellows Bottom Wooden Board (teardrop/paddle shape resting flat on cart bed)
    # Left narrow neck (x=8..14), wide body (x=15..34), right tail lug (x=35..38)
    for x in range(8, 37):
        if x < 14:
            y_top = 15
            y_bot = 18
        elif x < 31:
            y_top = 13
            y_bot = 20
        else:
            y_top = 14
            y_bot = 19
        vline(img, x, y_top, y_bot, dwd[1])
        vline(img, x, y_top + 1, y_bot - 1, wd[3])
        put(img, x, y_bot - 1, wd[2])

    # 6. Short Brass Nozzle (snout) projecting left from the wooden collar block (x=2..8)
    # Clearly short, tapered square/octagonal tuyere nozzle - NOT a long cannon barrel!
    # Wooden head block / collar at x=7..10, y=11..18
    rect(img, 7, 11, 10, 18, wd[0])
    rect(img, 8, 12, 10, 15, wd[5])
    rect(img, 8, 16, 10, 17, wd[3])
    # Brass collar ring at x=6..7, y=12..17
    vline(img, 7, 12, 17, yel[0])
    vline(img, 6, 12, 17, yel[3])
    put(img, 6, 12, yel[0])
    put(img, 6, 13, yel[5])
    put(img, 6, 17, yel[0])
    # Short tapered brass snout x=2..5
    # x=5..4: y=13..16; x=2..3: y=14..16
    for x in (4, 5):
        put(img, x, 12, yel[0])
        put(img, x, 13, yel[5])
        put(img, x, 14, yel[4])
        put(img, x, 15, yel[2])
        put(img, x, 16, yel[1])
        put(img, x, 17, yel[0])
    for x in (2, 3):
        put(img, x, 13, yel[0])
        put(img, x, 14, yel[5] if x == 3 else yel[4])
        put(img, x, 15, yel[3])
        put(img, x, 16, yel[1])
        put(img, x, 17, yel[0])
    # Tiny dark tip aperture on left edge x=1
    put(img, 1, 14, yel[0])
    put(img, 1, 15, ink[0])
    put(img, 1, 16, yel[0])

    # 7. Pleated Red Leather Sides (the defining feature of the bellows!)
    # Wide expandable leather chamber between top board and bottom board, x=10..35.
    # Because the top board is angled up toward the right (inflated bellows), the leather spans
    # from narrow on left (y=12..17) to tall & wide on right (y=6..19), showing 3 distinct horizontal accordion pleats
    # with zig-zag left/right silhouettes and deep fold creases!
    for x in range(10, 36):
        t = (x - 10) / 25.0  # 0.0 at hinge (left) to 1.0 at wide rear (right)
        y_top = int(round(11 - 5.5 * t))  # rises from 11 up to 5/6
        y_bot = int(round(17 + 2.5 * t))  # drops from 17 down to 19/20
        h = max(1, y_bot - y_top)

        for y in range(y_top, y_bot + 1):
            # Normalized vertical position inside leather wall (0..1) where accordion folds run lengthwise
            rel = (y - y_top) / float(h)
            # Create 3 distinct accordion pleats!
            # Fold valleys at rel ~ 0.33, 0.67, ridges at ~ 0.16, 0.50, 0.83
            fold_pos = (rel * 3.0) % 1.0
            pleat_idx = int(rel * 3.0)

            # Zig-zag indent on outer edges at fold valleys so silhouette itself is unmistakably accordion-pleated
            is_valley = (0.82 <= fold_pos or fold_pos <= 0.15) and (0.12 < rel < 0.88)

            if is_valley and (x == 35 or x == 34 and t > 0.9):
                continue  # zig-zag notch on right silhouette!

            if y == y_top or y == y_bot:
                col = mapl[0]
            elif x == 10 or x == 35 or (is_valley and x == 34):
                col = mapl[0]
            else:
                if is_valley:
                    # Deep dark crease between pleats
                    col = mapl[1] if x > 22 else mapl[0]
                elif fold_pos < 0.48:
                    # Upper-facing facet of a leather pleat (catches top-left light!)
                    if x < 24:
                        col = red[4] if fold_pos < 0.32 else red[3]
                    else:
                        col = red[3] if fold_pos < 0.32 else red[2]
                else:
                    # Lower-facing facet of a leather pleat (in shadow)
                    col = red[2] if x < 20 else mapl[2]

                # Add vertical rib/crease lines for flexible leather segments
                if x in (15, 20, 25, 30) and not is_valley:
                    col = red[3] if col == red[4] else (mapl[2] if col in (red[2], red[3]) else col)

            put(img, x, y, col)

    # Highlight bright specular ridge dots along the 3 leather pleats so they pop at 1x
    for pleat_k in (0, 1, 2):
        for x in range(12, 34):
            t = (x - 10) / 25.0
            y_top = int(round(11 - 5.5 * t))
            y_bot = int(round(17 + 2.5 * t))
            h = max(1, y_bot - y_top)
            ry = y_top + int(round((pleat_k + 0.28) / 3.0 * h))
            if y_top < ry < y_bot:
                put(img, x, ry, red[5] if x < 25 else red[4])

    # 8. Bellows Top Flat Wooden Board (3/4 top-down visible paddle plane!)
    # Clearly flat broad tear-drop/shield-shaped wooden board on top of the leather, angled up to the right.
    # Narrow hinge at left (x=10..14), swelling wide in middle (x=15..32, height 7-8px of top surface!),
    # plus rear handle lug (x=33..38).
    for x in range(10, 39):
        t = min(1.0, max(0.0, (x - 10) / 23.0))
        # Centerline of top board tilts upward toward right, and projects slightly up-back in 3/4 view
        cy = 10.5 - 5.2 * t
        if x < 14:
            half_h = 1.6 + (x - 10) * 0.45
        elif x <= 29:
            # Broad flat paddle body (top plane ~35% of bellows height!)
            arch = math.sin(((x - 13) / 18.0) * math.pi)
            half_h = 3.2 + 1.4 * arch
        elif x <= 33:
            half_h = 3.5 - (x - 29) * 0.45
        else:
            # Rear wooden handle/lug of top board
            half_h = 1.6

        yt = int(round(cy - half_h))
        yb = int(round(cy + half_h))

        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 10 or x == 38:
                put(img, x, y, ced[0])
            elif y == yb - 1:
                # Front-facing thickness edge of the flat wooden top board
                put(img, x, y, ced[2])
            elif y == yt + 1:
                # Bright top-left lit edge of wooden board
                put(img, x, y, ced[6] if x < 28 else ced[5])
            else:
                # Wood grain across flat top board
                grain = ced[5] if ((x + y * 4) % 9 != 0) else ced[4]
                if x > 30:
                    grain = ced[4]
                put(img, x, y, grain)

        # Decorative brass/iron tacks along the front rim of the top wooden board (classic bellows detail!)
        if x in (13, 17, 21, 25, 29, 32):
            put(img, x, yb - 1, yel[4])

    # Central circular air-valve flap / leather hole on top wooden board (unmistakable bellows cue!)
    rect(img, 22, 5, 25, 7, ced[1])
    hline(img, 23, 24, 6, mapl[2])
    put(img, 23, 5, ced[3])

    # Leather hinge strap across narrow neck at x=11..12
    for y in range(9, 13):
        put(img, 11, y, mapl[1])
        put(img, 12, y, red[3] if y < 11 else mapl[2])

    # 9. Broad Treadle / Foot-Pedal Lever tipped toward viewer (front-right / mid-front)
    # Linked by a leather/iron strap from the bellows tail down to a wide wooden foot treadle in front of the cart
    # Connecting rod/strap on right rear (x=35..36, y=8..19)
    vline(img, 36, 7, 18, st[1])
    vline(img, 37, 7, 18, st[3])

    # Broad wooden treadle paddle tipped toward the viewer in the lower-right foreground (x=28..39, y=22..29)
    # Angled forward-downward toward viewer
    treadle_pts = [(30, 21), (36, 20), (40, 26), (33, 28)]
    draw.polygon(treadle_pts, fill=ced[4], outline=wd[0])
    # Shade and wood slats on broad treadle top plane + thick front lip
    hline(img, 31, 35, 21, ced[5])
    hline(img, 32, 37, 23, ced[4])
    hline(img, 33, 38, 25, ced[5])
    # Treadle front thickness (y=27..29)
    hline(img, 33, 39, 27, wd[3])
    hline(img, 33, 40, 28, wd[0])
    put(img, 34, 24, wd[2])
    put(img, 36, 24, wd[2])

    # 10. Front Oak Wheel of the handcart (foreground center-left, x=17..29, y=20..30)
    # Drawn in foreground overlapping the cart bed skirt
    draw_wheel(img, 23, 25, 5, 5, is_back=False)

    return img


def draw_cowbell(img, x0, y0, w, h, tilt=0):
    # Draws a folded Trapezoidal Copper Cowbell in 3/4 top-down view:
    # - Clearly visible rectangular/rounded-square top shoulder plane (3-4px tall, ~30% of bell height)
    # - Flared trapezoidal copper front body with hammered seam & warm metallic ramp
    # - Side wall depth on right side
    # - Bottom rim showing only a clean curved metal lip and a small iron/brass clapper ball peeking out
    #   (NO deep dark hollow hood opening that could read as a hooded face!)
    cha = PAL["cha"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    st = PAL["steel"]
    wd = PAL["wood"]

    top_h = 3  # 3/4 top plane height

    # 1. Top shoulder plane of the folded copper bell (narrower than bottom mouth)
    tw = w - 2
    tx0 = x0 + 1
    tx1 = tx0 + tw - 1

    for dy in range(top_h):
        y = y0 + dy
        inset = 1 if dy == 0 else 0
        for x in range(tx0 + inset, tx1 - inset + 1):
            if dy == 0 or x == tx0 + inset or x == tx1 - inset:
                put(img, x, y, cha[0])
            elif dy == 1:
                put(img, x, y, org[5] if x < (tx0 + tx1) // 2 + 1 else org[4])
            else:
                # Front ridge of top plane (bright specular highlight!)
                put(img, x, y, yel[5] if x <= tx0 + 3 else (org[5] if x < tx1 - 1 else org[3]))

    # 2. Front and right-side trapezoidal folded copper faces
    body_y0 = y0 + top_h
    body_h = h - top_h
    for by in range(body_h):
        y = body_y0 + by
        # Flare outward toward bottom mouth
        flare = 1 if by >= body_h // 2 else 0
        lx = x0 + 1 - flare + (tilt if by > body_h // 2 else 0)
        rx = x0 + w - 2 + flare + (tilt if by > body_h // 2 else 0)
        side_x = rx - 1  # right 2px form the 3/4 side-plane of the folded rectangular bell

        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                put(img, x, y, cha[0])
            elif by == body_h - 1:
                # Bottom copper rim outline (bright lit rim on left, dark copper on right - NO cavernous black hood!)
                put(img, x, y, cha[1] if x >= side_x - 1 else cha[0])
            elif by == body_h - 2:
                # Flared lip highlight above bottom rim
                put(img, x, y, org[4] if x < side_x - 1 else cha[2])
            else:
                # Main copper front face vs right folded side face
                if x >= side_x:
                    # Darker 3/4 right side face + folded seam
                    col = cha[2] if (by % 3 != 0) else cha[1]
                elif x == lx + 1:
                    # Reflected edge + bright left highlight vertical band
                    col = org[4] if by > 2 else org[5]
                elif x == lx + 2:
                    col = yel[5] if by < 3 else org[5]
                elif x <= (lx + side_x) // 2 + 1:
                    # Warm copper mid-light with subtle hammered texture
                    col = org[4] if ((x + by) % 4 != 0) else org[3]
                else:
                    # Warm copper mid-shadow toward right fold ridge
                    col = org[3] if ((x * 2 + by) % 5 != 0) else cha[4]

                # Folded copper rivet seam running down right-front ridge
                if x == side_x - 1:
                    col = org[5] if by % 2 == 0 else cha[3]

                put(img, x, y, col)

    # 3. Underside sliver & Small Clapper Ball hanging out at the bottom rim!
    # Keep underside just 1px thin muted copper-shadow with a bright round steel/iron clapper ball protruding below
    rim_y = y0 + h - 1
    cx = x0 + (w // 2) + tilt
    # Thin shaded inner lip (only 1px high, warm dark bronze cha[1], NOT a tall dark hood)
    hline(img, cx - 2, cx + 2, rim_y, cha[1])
    # Small clapper ball clearly visible hanging below the bottom rim (2x3 / 3x2 rounded clapper)
    put(img, cx, rim_y, st[3])
    put(img, cx - 1, rim_y + 1, st[0])
    put(img, cx, rim_y + 1, st[5])      # bright metallic glint on clapper ball!
    put(img, cx + 1, rim_y + 1, st[2])
    put(img, cx + 2, rim_y + 1, st[0])
    put(img, cx - 1, rim_y + 2, st[0])
    put(img, cx, rim_y + 2, st[2])
    put(img, cx + 1, rim_y + 2, st[1])
    put(img, cx, rim_y + 3, st[0])

    # 4. Top iron/copper suspension loop on the bell's top plane
    lx_mid = x0 + w // 2
    put(img, lx_mid - 1, y0, cha[0])
    put(img, lx_mid, y0, org[5])
    put(img, lx_mid + 1, y0, cha[2])


def make_copper_cowbells():
    # 32x32: Three copper cowbells hanging side by side from a sturdy wooden crossbar/rack by leather straps,
    # seen in 3/4 top-down side view, with small clappers clearly showing at the bottom rims.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pave = PAL["pavement"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    dwd = PAL["darkwood"]
    red = PAL["red"]
    mapl = PAL["maple"]
    yel = PAL["yellow"]
    st = PAL["steel"]

    # 1. Soft opaque contact shadows under side posts and beneath the three hanging bells
    draw.ellipse([1, 28, 30, 31], fill=pave[1])
    draw.ellipse([5, 29, 26, 30], fill=pave[0])
    # Foot shadows for wooden rack A-frame/posts
    rect(img, 1, 28, 5, 30, ink[1])
    rect(img, 26, 28, 30, 30, ink[1])

    # 2. Wooden Rack Side Posts / Wall-Bracket Uprights (gives solid 3/4 top-down grounding & fills 32x32 nicely)
    # Left upright post with 3/4 top & front/side planes + small base foot
    # Base foot left (x=1..5, y=25..29)
    rect(img, 1, 25, 5, 29, wd[0])
    hline(img, 2, 4, 26, ced[4])
    hline(img, 2, 4, 27, wd[4])
    hline(img, 2, 4, 28, wd[2])
    # Left vertical post (x=2..4, y=4..26)
    vline(img, 1, 5, 25, wd[0])
    vline(img, 2, 5, 26, ced[4])
    vline(img, 3, 5, 26, wd[4])
    vline(img, 4, 5, 25, wd[1])

    # Right upright post + base foot (x=26..30, y=5..29)
    rect(img, 26, 25, 30, 29, wd[0])
    hline(img, 27, 29, 26, ced[4])
    hline(img, 27, 29, 27, wd[4])
    hline(img, 27, 29, 28, wd[2])
    vline(img, 27, 5, 25, wd[0])
    vline(img, 28, 5, 26, ced[3])
    vline(img, 29, 5, 26, wd[3])
    vline(img, 30, 5, 25, wd[0])

    # 3. Horizontal Wooden Bar across the top in strict 3/4 top-down view (x=1..30, y=2..8)
    # Top plane of wooden beam: y=2..5 (4px tall visible top plane!)
    # Front face of wooden beam: y=6..8 (3px tall front face)
    rect(img, 1, 2, 30, 8, wd[0])
    # Top plane (lit from top-left)
    hline(img, 2, 29, 3, ced[6])
    for x in range(2, 30):
        put(img, x, 4, ced[5] if (x % 6 != 0) else ced[4])
        put(img, x, 5, ced[4] if x < 24 else ced[3])
    # Front face of beam
    for x in range(2, 30):
        put(img, x, 6, wd[4] if (x % 7 != 0) else wd[3])
        put(img, x, 7, wd[2])
    # End-grain cap on right side of wooden bar (x=29..30)
    put(img, 29, 4, ced[3])
    put(img, 29, 6, wd[2])
    # Iron nail heads on beam ends
    put(img, 3, 6, st[4])
    put(img, 28, 6, st[3])

    # 4. Three Leather Straps wrapping over the 3/4 wooden bar & buckled down to the three bells!
    # Centers of the 3 bells: x_centers = [8, 16, 23] (hanging side by side with clear separation!)
    # Vary strap lengths slightly by 1px so the three bells hang naturally & rhythmically
    bell_specs = [
        # (x0, bell_y0, width, height, strap_x, buckle_y)
        (4,  13, 8, 12, 7,  10),   # Left copper cowbell
        (12, 14, 8, 13, 15, 11),   # Middle slightly larger/lower copper cowbell
        (20, 13, 8, 12, 23, 10),   # Right copper cowbell
    ]

    for (bx0, by0, bw, bh, sx, bky) in bell_specs:
        # Leather strap wrapping right over the TOP plane of the wooden bar (y=2..8) and hanging down to by0
        # Top wrap on beam (y=2..5): dark red-brown leather contrast against light cedar/oak beam!
        for y in range(2, 6):
            put(img, sx - 1, y, dwd[0])
            put(img, sx, y, red[3] if y == 3 else mapl[3])
            put(img, sx + 1, y, mapl[2] if y == 3 else mapl[1])
            put(img, sx + 2, y, dwd[0])
        # Front wrap & hanging strap down to bell top loop (y=6..by0)
        for y in range(6, by0 + 1):
            put(img, sx - 1, y, dwd[0])
            put(img, sx, y, mapl[3] if y < 9 else mapl[2])
            put(img, sx + 1, y, mapl[1])
            put(img, sx + 2, y, dwd[0])
        # Tiny brass buckle on each leather strap!
        put(img, sx, bky, yel[5])
        put(img, sx + 1, bky, yel[3])
        put(img, sx, bky + 1, yel[2])

    # 5. Draw the Three Folded Copper Cowbells hanging side by side, seen from 3/4 side-front,
    #    each with its 3/4 top shoulder plane, hammered copper body, and small clapper at bottom rim!
    draw_cowbell(img, 4,  13, 8, 12, tilt=0)
    draw_cowbell(img, 12, 14, 8, 13, tilt=0)
    draw_cowbell(img, 20, 13, 8, 12, tilt=0)

    return img


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bellows-cart": (make_bellows_cart(), (48, 32)),
        "fa-copper-cowbells": (make_copper_cowbells(), (32, 32)),
    }

    for sp_id, (img, size) in sprites.items():
        validate_sprite(img, size, sp_id)
        out_path = os.path.join(out_dir, f"{sp_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()