import math
import os
import sys
from PIL import Image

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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def stamp_grid(img, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, x0 + dx, y0 + dy, cmap[ch])


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_cork_slipper_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    red = PAL["red"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under the oval woven bin
    for y in range(26, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.2
            ny = (y - 27.6) / 2.4
            d2 = nx * nx + ny * ny
            if d2 <= 0.65:
                put(img, x, y, asphalt[0])
            elif d2 <= 1.0:
                put(img, x, y, asphalt[1])

    # Oval basket geometry in 3/4 top-down perspective
    cx = 15.5
    rim_cy, rim_rx, rim_ry = 14.0, 12.6, 5.2
    base_cy, base_rx, base_ry = 24.4, 10.2, 3.6

    def back_rim_y(x):
        dx = (x - cx) / rim_rx
        if abs(dx) > 1.0:
            return None
        return int(round(rim_cy - rim_ry * math.sqrt(max(0.0, 1.0 - dx * dx))))

    def front_rim_y(x):
        dx = (x - cx) / rim_rx
        if abs(dx) > 1.0:
            return None
        return int(round(rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - dx * dx))))

    def base_bottom_y(x):
        dx = (x - cx) / base_rx
        if abs(dx) <= 1.0:
            return int(round(base_cy + base_ry * math.sqrt(max(0.0, 1.0 - dx * dx))))
        return None

    # 2. Back rim and dark hollow interior of the woven bin
    for x in range(3, 29):
        yb = back_rim_y(x)
        yf = front_rim_y(x)
        if yb is None or yf is None:
            continue
        put(img, x, yb, wood[0])
        braid = (x % 3 == 0)
        if x < 14:
            rim_col = wood[5] if not braid else wood[3]
        elif x < 21:
            rim_col = wood[4] if not braid else wood[2]
        else:
            rim_col = wood[3] if not braid else wood[1]
        if yb + 1 <= yf:
            put(img, x, yb + 1, rim_col)
        for y in range(yb + 2, yf + 1):
            put(img, x, y, wood[1] if (y == yb + 2 and x < 18) else wood[0])

    # Shared color map for red cloth slippers with thick tan cork soles
    slipper_map = {
        "r": red[0],
        "1": red[1],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
        "c": cedar[0],
        "s": cedar[2],
        "n": cedar[3],
        "m": cedar[4],
        "t": cedar[5],
        "l": cedar[6],
    }

    # 3. Back & center slippers tucked inside the bin, pointing in varied directions
    # Slipper A: back-left, rounded red toe + thick cork sole pointing UP-LEFT over back rim
    slipper_a = [
        "..rrrr......",
        ".r4543r.....",
        "r444332r....",
        "r4333254rr..",
        "ct4325r112r.",
        "clts2r1mm23r",
        ".cltmrmttm2r",
        "..cstmttmscc",
        "....csmssc..",
        "......ccc...",
    ]
    stamp_grid(img, 2, 4, slipper_a, slipper_map)

    # Slipper B: back-right, rounded red toe + thick cork sole pointing UP-RIGHT over back rim
    slipper_b = [
        "......rrrr..",
        ".....r4543r.",
        "....r443332r",
        "..rr4433322r",
        ".r311r4332sc",
        "r42mm1r22tmc",
        "r3mttmr2mtsc",
        "ccsmttmsstc.",
        "..cssmssc...",
        "...cccc.....",
    ]
    stamp_grid(img, 18, 4, slipper_b, slipper_map)

    # Slipper C: center-nestled inside the pile, toe pointing UP-CENTER behind front rim
    slipper_c = [
        "..rrrrr..",
        ".r45432r.",
        "r443332cr",
        "r43322tmc",
        "r34432msc",
        "r1112rmc.",
        "rmttm1sc.",
        "csmtmsc..",
        ".ccccc...",
    ]
    stamp_grid(img, 11, 10, slipper_c, slipper_map)

    # 4. Woven basket front wall & braided front rim (drawn over interior slipper heels)
    basket_wall_pixels = set()
    for y in range(13, 29):
        # Tapered horizontal span from rim (y=14 -> rx=12.6) down to base (y=24.4 -> rx=10.2)
        t = max(0.0, min(1.0, (y - 14.0) / 10.4))
        half_w = rim_rx * (1.0 - t) + base_rx * t
        x_min = int(math.ceil(cx - half_w))
        x_max = int(math.floor(cx + half_w))
        for x in range(x_min, x_max + 1):
            yf = front_rim_y(x)
            if yf is None:
                yf = int(round(rim_cy))
            if y < yf:
                continue
            # Check bottom boundary against curved basket base
            yb_bot = base_bottom_y(x)
            if yb_bot is None:
                # Tapered side flank connecting outer rim down to base corner
                if x < cx:
                    max_side_y = int(round(14.0 + (x - 3.0) * 4.2))
                else:
                    max_side_y = int(round(14.0 + (28.0 - x) * 4.2))
                if y > max_side_y:
                    continue
                is_bottom_edge = (y == max_side_y)
            else:
                if y > yb_bot:
                    continue
                is_bottom_edge = (y == yb_bot)

            is_side_edge = (x == x_min or x == x_max)
            row_from_rim = y - yf

            # Horizontal lighting factor from top-left light source (0=lit left, 1=shaded right)
            lx = (x - 3.0) / 25.0

            if is_side_edge or is_bottom_edge or row_from_rim == 0:
                col = wood[0]
            elif row_from_rim in (1, 2):
                # Braided front rim rope
                twist = (x + row_from_rim) % 3
                if lx < 0.38:
                    col = wood[6] if (row_from_rim == 1 and twist == 0) else (wood[5] if twist != 2 else wood[3])
                elif lx < 0.72:
                    col = wood[5] if (row_from_rim == 1 and twist == 0) else (wood[4] if twist != 2 else wood[2])
                else:
                    col = wood[4] if (row_from_rim == 1 and twist == 0) else (wood[3] if twist != 2 else wood[1])
            elif row_from_rim == 3:
                # Deep crease tucked directly beneath the braided rim
                col = wood[1] if lx < 0.55 else wood[0]
            elif yb_bot is not None and y == yb_bot - 1:
                # Woven bottom foot band
                col = wood[4] if lx < 0.35 else (wood[3] if lx < 0.7 else wood[2])
            else:
                # Curved crisscross wicker reed weave following the oval rim
                wrow = row_from_rim - 4
                band = wrow // 2
                sub = wrow % 2
                phase = (x + band * 2) % 4
                if phase == 3:
                    # Vertical warp stake crossing over
                    col = wood[2] if lx < 0.5 else wood[1]
                else:
                    # Horizontal woven reed strip
                    if lx < 0.36:
                        col = wood[5] if sub == 0 else wood[4]
                    elif lx < 0.70:
                        col = wood[4] if sub == 0 else wood[3]
                    else:
                        col = wood[3] if sub == 0 else wood[2]

            put(img, x, y, col)
            basket_wall_pixels.add((x, y))

    # Small woven side ear handles on left and right rims
    left_handle = [
        ".ww",
        "w65",
        "w51",
        "w41",
        ".ww",
    ]
    right_handle = [
        "ww.",
        "32w",
        "13w",
        "12w",
        "ww.",
    ]
    handle_map = {
        "w": wood[0],
        "1": wood[1],
        "2": wood[2],
        "3": wood[3],
        "4": wood[4],
        "5": wood[5],
        "6": wood[6],
    }
    stamp_grid(img, 1, 12, left_handle, handle_map)
    stamp_grid(img, 28, 12, right_handle, handle_map)

    # 5. Foreground slippers spilling toes & thick cork soles out over the front rim
    # Slipper D: front-left, heel footbed inside bin, red toe & cork sole pointing DOWN-LEFT
    slipper_d = [
        "......ccccc.",
        ".....clttmsc",
        "...rr41mtmmc",
        "..r454r1mtsc",
        ".r45434r1sc.",
        "r4433323rc..",
        "r4333222r...",
        "clt3222sc...",
        "clttmmsc....",
        ".cltmsc.....",
        "..cccc......",
    ]
    # Slipper E: front-right, heel footbed inside bin, red toe & cork sole pointing DOWN-RIGHT
    slipper_e = [
        ".ccccc.......",
        "ctttmscrrr...",
        "cmttm1r454rr.",
        "csmm1r443332r",
        ".csm1r433322r",
        "..cst2433222r",
        "...ctm322212r",
        "....ctm2211sc",
        ".....ctmmmssc",
        "......ctmssc.",
        ".......cccc..",
    ]

    # Cast 1px contact shadow onto the woven basket wall under overhanging foreground toes
    for x0, y0, grid in ((2, 13, slipper_d), (18, 13, slipper_e)):
        for dy, row in enumerate(grid):
            for dx, ch in enumerate(row):
                if ch != ".":
                    sx, sy = x0 + dx, y0 + dy + 1
                    if (sx, sy) in basket_wall_pixels and sy >= 19:
                        put(img, sx, sy, wood[0])

    stamp_grid(img, 2, 13, slipper_d, slipper_map)
    stamp_grid(img, 18, 13, slipper_e, slipper_map)

    return img


def draw_wedge_pillow_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    coolwhite = PAL["coolwhite"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow underneath the pillow stack
    for x in range(4, 28):
        put(img, x, 27, asphalt[0] if 6 <= x <= 25 else asphalt[1])
    for x in range(7, 25):
        put(img, x, 28, asphalt[1])

    # 2. Bottom Yellow Wedge Cushion: thick bolster on LEFT (x=3..5), tapering thin to RIGHT (x=27)
    # Left rounded top-left bolster shoulder peeking under the thin left edge of the blue top wedge
    put(img, 3, 9, yellow[0])
    put(img, 4, 8, yellow[0])
    put(img, 4, 9, cream[6])
    for y in range(10, 16):
        put(img, 3, y, yellow[0])
        put(img, 4, y, yellow[4] if y < 14 else cream[6])

    # Plump left vertical bolster outline & piped seam (y=16..25)
    for y in range(16, 26):
        put(img, 3, y, yellow[0])
        if y == 25:
            put(img, 4, y, cream[5])
        else:
            put(img, 4, y, cream[6] if y <= 21 else yellow[5])
    put(img, 4, 26, yellow[0])

    # Front face of Bottom Yellow Wedge across x=5..27 (clean 3:1 diagonal slope)
    for x in range(5, 28):
        step = (x - 5) // 3  # 0 at x=5..7 down to 7 at x=26..27
        y_diag_pipe = 17 + step

        # Top diagonal piped welt seam of yellow cushion
        if step <= 2:
            pipe_col = cream[6]
        elif step <= 5:
            pipe_col = yellow[5]
        else:
            pipe_col = cream[4]

        if x == 27:
            # Rightmost thin pointed corner outline of yellow wedge
            put(img, 27, 24, yellow[0])
            put(img, 27, 25, yellow[0])
            continue

        put(img, x, y_diag_pipe, pipe_col)

        # Bottom outline & bottom horizontal piped welt seam
        put(img, x, 26, yellow[0])
        if x <= 13:
            bpipe = cream[5]
        elif x <= 21:
            bpipe = cream[4]
        else:
            bpipe = yellow[3]
        put(img, x, 25, bpipe)

        # Plush yellow fabric interior between diagonal piping and bottom piping
        for y in range(y_diag_pipe + 1, 25):
            if y == y_diag_pipe + 1 and y < 24:
                # Subtle fabric tuck right below the corded piping
                col = yellow[3] if x <= 11 else yellow[2]
            elif y == 24:
                # Lower rounded underside shading above bottom piping
                col = yellow[2] if x <= 15 else yellow[1]
            else:
                # Convex lit pillow belly (brightest toward upper-left thick end)
                if x <= 11 and y <= 21:
                    col = yellow[5] if (x in (7, 8) and y == 19) else yellow[4]
                elif x <= 17:
                    col = yellow[4] if (x <= 14 and y <= 21) else yellow[3]
                else:
                    col = yellow[2]
            put(img, x, y, col)

    # Small upholstery gather creases pulling from the piped seams on the yellow wedge
    put(img, 5, 19, yellow[3])
    put(img, 5, 22, yellow[2])
    put(img, 10, 19, yellow[2])
    put(img, 15, 21, yellow[2])
    put(img, 20, 23, yellow[1])

    # 3. Top Blue Wedge Cushion: thin pointed lip on LEFT (x=5), thick bolster on RIGHT (x=28)
    # 3a. Top horizontal plane (y=4..13, ~43% of cushion stack height)
    for x in range(5, 29):
        if x == 5:
            # Thin left rounded edge resting on yellow bolster
            for y in range(6, 15):
                put(img, 5, y, blue[0])
            continue
        if x == 28:
            # Thick right bolster outer outline (y=6..21, pinching inward at y=22..23 seam)
            for y in range(6, 22):
                put(img, 28, y, blue[0])
            continue

        # Gently crowned plush pillow top silhouette
        if x in (6, 27):
            y_top = 5
        else:
            y_top = 4
        put(img, x, y_top, blue[0])

        # Back-top perimeter piped seam (1px inside top outline)
        y_back_pipe = y_top + 1
        put(img, x, y_back_pipe, coolwhite[5] if 9 <= x <= 16 else (coolwhite[4] if x <= 22 else blue[5]))

        # Front-top horizontal piped seam separating top plane from front plane
        y_front_pipe = 12 if x in (6, 27) else 13
        put(img, x, y_front_pipe, coolwhite[4] if x <= 14 else (blue[5] if x <= 23 else coolwhite[3]))

        # Vertical left/right perimeter piping on top plane ends
        if x == 6:
            for y in range(y_back_pipe, y_front_pipe + 1):
                put(img, 6, y, coolwhite[4])
            continue
        if x == 27:
            for y in range(y_back_pipe, y_front_pipe + 1):
                put(img, 27, y, blue[5] if y <= 9 else coolwhite[2])
            continue

        # Plush blue fabric crown across top plane (y_back_pipe + 1 .. y_front_pipe - 1)
        for y in range(y_back_pipe + 1, y_front_pipe):
            if y == y_back_pipe + 1 and x >= 19:
                col = blue[3]
            elif y == y_front_pipe - 1:
                # Subtle crease tuck right behind front-top piping cord
                col = blue[3] if x <= 15 else blue[2]
            elif x <= 17 and y <= 9:
                col = blue[5] if (x in (10, 11, 12) and y == 7) else blue[4]
            elif x <= 22 and y <= 10:
                col = blue[4] if (x + y) % 2 == 0 and x <= 19 else blue[3]
            else:
                col = blue[3] if y <= 10 else blue[2]
            put(img, x, y, col)

    # Corner pleat tucks and two tufted cushion stitch dimples on top blue surface
    put(img, 7, 6, blue[3])
    put(img, 26, 6, blue[2])
    put(img, 7, 12, blue[2])
    put(img, 26, 12, blue[2])
    # Left tuft dimple
    put(img, 12, 8, blue[2])
    put(img, 11, 8, blue[5])
    put(img, 13, 9, blue[3])
    # Right tuft dimple
    put(img, 21, 8, blue[2])
    put(img, 20, 8, blue[4])
    put(img, 22, 9, blue[2])

    # 3b. Front face of Top Blue Wedge across x=5..27 (matching 3:1 diagonal slope)
    for x in range(5, 28):
        step = (x - 5) // 3  # 0 at x=5..7 down to 7 at x=26..27
        y_blue_diag_pipe = 15 + step
        y_crevice = 16 + step

        # Deep contact crevice shadow between the two stacked wedges
        put(img, x, y_crevice, blue[0])

        if x == 5:
            put(img, 5, 15, blue[0])
            continue

        # Right vertical bolster piped seam (x=27, y=13..22)
        if x == 27:
            for y in range(13, y_blue_diag_pipe + 1):
                put(img, 27, y, coolwhite[2] if y <= 18 else blue[4])
            continue

        # Bottom diagonal piped welt seam of blue cushion
        if step <= 2:
            dpipe = coolwhite[4]
        elif step <= 5:
            dpipe = blue[5]
        else:
            dpipe = coolwhite[3]
        put(img, x, y_blue_diag_pipe, dpipe)

        # Plush blue front wedge fabric between front-top piping and diagonal piping
        y_start = 13 if x == 6 else 14
        for y in range(y_start, y_blue_diag_pipe):
            if y == y_start and (y_blue_diag_pipe - y_start) >= 3:
                col = blue[2]
            elif y == y_blue_diag_pipe - 1 and (y_blue_diag_pipe - y_start) >= 3:
                col = blue[1] if x >= 17 else blue[2]
            else:
                if x <= 16:
                    col = blue[3]
                elif x <= 22:
                    col = blue[3] if y <= 16 else blue[2]
                else:
                    col = blue[2] if y <= 18 else blue[1]
            put(img, x, y, col)

    # Small upholstery gather ticks pulling into the piped seams on the blue front face
    put(img, 14, 17, blue[1])
    put(img, 19, 19, blue[1])
    put(img, 24, 20, blue[1])
    put(img, 26, 16, blue[1])
    put(img, 26, 19, blue[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-cork-slipper-bin": draw_cork_slipper_bin(),
        "fa-market-wedge-pillow-stack": draw_wedge_pillow_stack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()