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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {
    ramp: [hex_to_rgba(c, 255) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}
TRANSPARENT = (0, 0, 0, 0)


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def draw_cork_slipper_bin():
    """
    fa-market-cork-slipper-bin (32x32):
    Two broad red felt slippers stand heel-up in a shallow oval basket,
    showing thick cork soles above the rim while their rounded toes project
    through its low front.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Ground contact shadow under basket base and projecting slipper toes
    for y in range(23, 31):
        for x in range(2, 30):
            db = ((x - 15.5) / 12.6) ** 2 + ((y - 26.2) / 3.2) ** 2
            dl = ((x - 10.2) / 4.6) ** 2 + ((y - 27.6) / 2.2) ** 2
            dr = ((x - 20.8) / 4.6) ** 2 + ((y - 27.6) / 2.2) ** 2
            d = min(db, dl, dr)
            if d <= 0.62:
                put_px(img, x, y, sh_inner)
            elif d <= 1.0:
                put_px(img, x, y, sh_outer)

    # 2. Shallow oval basket: back rim & shaded woven interior
    for y in range(10, 25):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.2
            dy = (y - 16.5) / 6.0
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Back rim outline and rolled braid along top arc
                dx_in = (x - 15.5) / 12.1
                dy_in = (y - 16.8) / 5.0
                if dx_in * dx_in + dy_in * dy_in > 1.0 and y <= 18:
                    # Outer 1px rim check
                    dx_out = (x - 15.5) / 12.5
                    dy_out = (y - 16.5) / 5.3
                    if dx_out * dx_out + dy_out * dy_out > 1.0:
                        put_px(img, x, y, wood[0])
                    else:
                        if x < 13:
                            put_px(img, x, y, wood[5] if (x + y) % 2 == 0 else wood[4])
                        elif x < 19:
                            put_px(img, x, y, wood[4] if (x + y) % 2 == 0 else wood[3])
                        else:
                            put_px(img, x, y, wood[3] if (x + y) % 2 == 0 else wood[2])
                else:
                    # Shaded basket interior
                    weave = wood[2] if (y % 2 == 0 and (x + y // 2) % 2 == 0 and x > 14) else wood[1]
                    if y <= 13:
                        weave = wood[1]
                    put_px(img, x, y, weave)

    # 3. Helper to draw one heel-up slipper (thick cork sole above rim + broad red felt toe)
    def draw_slipper(cx_heel, cx_toe, is_left):
        rng = random.Random(101 if is_left else 202)
        # First pass: thick cork sole slab (raised heel block + side platform + outsole lip)
        cork_mask = set()
        footbed_mask = set()
        for y in range(3, 28):
            t = (y - 3) / 24.0
            cx = cx_heel * (1.0 - t) + cx_toe * t
            if y <= 16:
                # Upper raised cork heel and platform flank
                ay = (y - 9.5) / 6.8
                hw = 4.4 * math.sqrt(max(0.0, 1.0 - ay * ay * 0.72))
                if y <= 6:
                    ay_top = (y - 6.5) / 3.6
                    hw = 4.2 * math.sqrt(max(0.0, 1.0 - ay_top * ay_top))
                for x in range(int(math.floor(cx - hw - 1)), int(math.ceil(cx + hw + 2))):
                    if abs(x - cx) <= hw:
                        cork_mask.add((x, y))
                        # Recessed sculpted cork heel footbed inside the thick cork rim
                        if 6 <= y <= 12 and abs(x - cx) <= hw - 1.5:
                            footbed_mask.add((x, y))
            elif 23 <= y <= 27:
                # Thin cork outsole peeking under the projecting rounded front toe
                ay_toe = (y - 23.0) / 4.2
                hw = 4.45 * math.sqrt(max(0.0, 1.0 - ay_toe * ay_toe))
                for x in range(int(math.floor(cx - hw - 1)), int(math.ceil(cx + hw + 2))):
                    if abs(x - cx) <= hw:
                        cork_mask.add((x, y))

        for (x, y) in sorted(cork_mask):
            t = (y - 3) / 24.0
            cx = cx_heel * (1.0 - t) + cx_toe * t
            is_edge = any(
                (x + nx, y + ny) not in cork_mask
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put_px(img, x, y, cedar[0])
            elif (x, y) in footbed_mask:
                # Concave heel cup: shaded under top-left cork lip, warmer toward bottom-right
                rel_x = x - cx
                if y <= 7 or rel_x < -0.8:
                    c = cedar[2]
                elif y >= 10 and rel_x > 0.3:
                    c = cedar[4]
                else:
                    c = cedar[3]
                if rng.random() < 0.18:
                    c = cedar[2]
                put_px(img, x, y, c)
            else:
                # Thick outer cork heel rim & sole wall (3-4px thick above basket rim)
                rel_x = x - cx
                if y >= 24:
                    c = cedar[4] if rel_x < -0.5 else (cedar[3] if rel_x < 1.5 else cedar[2])
                else:
                    light = -rel_x * 0.45 - (y - 8.0) * 0.25
                    if light > 1.1:
                        c = cedar[6]
                    elif light > 0.3:
                        c = cedar[5]
                    elif light > -0.6:
                        c = cedar[4]
                    elif light > -1.4:
                        c = cedar[3]
                    else:
                        c = cedar[2]
                    if rng.random() < 0.22 and c in (cedar[4], cedar[5]):
                        c = cedar[3]
                put_px(img, x, y, c)

        # Second pass: broad red felt vamp and rounded toe projecting forward (y = 11..26)
        felt_mask = set()
        for y in range(11, 27):
            t = (y - 3) / 24.0
            cx = cx_heel * (1.0 - t) + cx_toe * t
            # Arched collar at y=11..13, broad midfoot/vamp y=13..22, rounded toe y=21..26
            if y < 14:
                arch_y = 11.2 + 0.14 * ((x_test := 0) ** 2)  # base reference
                hw = 3.9 + (y - 11) * 0.25
                for x in range(int(math.floor(cx - 5)), int(math.ceil(cx + 6))):
                    collar_top = 11.1 + 0.13 * ((x - cx) ** 2)
                    if y >= collar_top and abs(x - cx) <= hw:
                        felt_mask.add((x, y))
            elif y <= 21:
                hw = 4.45
                for x in range(int(math.floor(cx - 5)), int(math.ceil(cx + 6))):
                    if abs(x - cx) <= hw:
                        felt_mask.add((x, y))
            else:
                ay = (y - 21.0) / 5.15
                hw = 4.45 * math.sqrt(max(0.0, 1.0 - ay * ay))
                for x in range(int(math.floor(cx - 5)), int(math.ceil(cx + 6))):
                    if abs(x - cx) <= hw:
                        felt_mask.add((x, y))

        for (x, y) in sorted(felt_mask):
            t = (y - 3) / 24.0
            cx = cx_heel * (1.0 - t) + cx_toe * t
            is_edge = any(
                (x + nx, y + ny) not in felt_mask
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put_px(img, x, y, red[0])
                continue

            # Cozy rolled felt collar highlight just inside top collar outline
            if (x, y - 1) in felt_mask and (x, y - 2) not in felt_mask and y <= 14:
                put_px(img, x, y, red[5] if (x - cx) < 0.8 else red[4])
                continue

            # Dome lighting across broad rounded red felt vamp & toe
            nx = (x - (cx - 1.1)) / 3.8
            ny = (y - 18.2) / 5.5
            d2 = nx * nx + ny * ny
            center_seam = abs(x - round(cx)) == 0 and 15 <= y <= 22

            if center_seam:
                c = red[4] if y % 2 == 0 else red[2]
            elif d2 < 0.16:
                c = red[5]
            elif d2 < 0.48 and x <= cx + 0.8 and y <= 22:
                c = red[4]
            elif d2 < 1.05 and x <= cx + 2.0 and y <= 24:
                c = red[3]
            elif x <= cx + 2.6 and y <= 24:
                c = red[2]
            else:
                c = red[1]
            put_px(img, x, y, c)

    # Draw left and right slippers before foreground basket side walls / low front lip
    draw_slipper(cx_heel=10.6, cx_toe=10.1, is_left=True)
    draw_slipper(cx_heel=20.4, cx_toe=20.9, is_left=False)

    # 4. Foreground shallow basket walls & dipped low front opening
    # Basket side walls rise high at left (x=2..6) and right (x=25..29),
    # then dip steeply down into a low front threshold (y=25..28) across x=8..23
    # so the two rounded red toes project forward over/through the low front.
    front_wall_mask = set()
    rim_pixels = set()
    for x in range(2, 30):
        dx_norm = abs(x - 15.5) / 13.2
        if dx_norm > 1.0:
            continue
        # Bottom outer contour of oval basket base
        y_bot = int(round(22.2 + 5.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 12.8) ** 2))))
        # Normal front rim of oval opening vs dipped low front cutout
        y_oval_front = 16.5 + 5.8 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        # Cutout dips down smoothly in middle x=6..25
        cut_t = max(0.0, 1.0 - (abs(x - 15.5) / 10.2) ** 2)
        y_top = int(round(y_oval_front + cut_t * 3.4))
        # On far left/right (x <= 5 or x >= 26), side wall wraps from y=16
        if abs(x - 15.5) >= 10.5:
            y_top = min(y_top, int(round(16.2 + (13.2 - abs(x - 15.5)) * 1.1)))

        for y in range(y_top, y_bot + 1):
            # Let the projecting toes (already drawn) stay IN FRONT OF the dipped low front sill!
            # Only draw basket wall in front where abs(x-15.5) >= 9.6 (outer side walls)
            # OR where existing pixel is transparent / shadow / basket interior (center gap & under toes).
            existing = img.getpixel((x, y))
            is_slipper_px = existing in red or existing in cedar
            if is_slipper_px and abs(x - 15.5) < 9.8 and y >= 18:
                continue
            front_wall_mask.add((x, y))
            if y <= y_top + 1:
                rim_pixels.add((x, y))

    for (x, y) in sorted(front_wall_mask):
        is_outline = False
        for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + nx, y + ny) not in front_wall_mask:
                nb = img.getpixel((x + nx, y + ny)) if (0 <= x + nx < 32 and 0 <= y + ny < 32) else TRANSPARENT
                # Outline against transparent, shadow, interior, or slipper boundary
                if nb == TRANSPARENT or nb in (sh_inner, sh_outer, wood[1], wood[2]) or ny in (-1, 1):
                    is_outline = True
                    break
                if nx in (-1, 1) and (x in (2, 29)):
                    is_outline = True
                    break
        if is_outline:
            put_px(img, x, y, wood[0])
        elif (x, y) in rim_pixels:
            # Rolled braided basket rim curving down to low front threshold
            if x < 10:
                put_px(img, x, y, wood[6] if (x + y) % 2 == 0 else wood[5])
            elif x < 21:
                put_px(img, x, y, wood[5] if (x + y) % 2 == 0 else wood[4])
            else:
                put_px(img, x, y, wood[4] if (x + y) % 2 == 0 else wood[3])
        else:
            # Woven wicker exterior texture shaded top-left to bottom-right
            weave_hi = (x + y) % 2 == 0
            if x < 9:
                put_px(img, x, y, wood[5] if weave_hi else wood[4])
            elif x < 21:
                put_px(img, x, y, wood[4] if weave_hi else wood[3])
            else:
                put_px(img, x, y, wood[3] if weave_hi else wood[2])

    return img


def draw_wedge_pillow_stack():
    """
    fa-market-wedge-pillow-stack (32x32):
    Three firm wedge cushions sit crosswise on a low pallet, their thick blue
    and ochre ends alternating to give the stack a sawtooth outline.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    blue = PAL["blue"]
    ochre = PAL["yellow"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Ground contact shadow under low wooden pallet and overhanging teeth
    draw.rectangle([3, 29, 28, 30], fill=sh_outer)
    draw.rectangle([2, 28, 29, 29], fill=sh_outer)
    draw.rectangle([4, 28, 27, 29], fill=sh_inner)

    # 2. Low wooden pallet with front-to-back deck slats (cushions sit crosswise across slats)
    # Top plane of pallet (visible on exposed right side x=24..28 under ochre overhang)
    slat_gaps = {6, 11, 16, 21, 25}
    for y in range(19, 24):
        t = (23 - y) / 4.0
        xl = int(round(2 + t * 2))
        xr = int(round(29 - t * 2))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 19:
                put_px(img, x, y, wood[0])
            elif x in slat_gaps:
                put_px(img, x, y, wood[0])
            else:
                # Cast shadow on right slats under middle ochre overhang
                if x >= 24 and y >= 20:
                    put_px(img, x, y, wood[2] if y == 23 else wood[1])
                else:
                    put_px(img, x, y, wood[5] if x < 14 else wood[4])

    # Pallet front deck edge (y = 23..25)
    for x in range(2, 30):
        put_px(img, x, 23, wood[0])
        if x in (2, 29) or x in slat_gaps:
            put_px(img, x, 24, wood[0])
            put_px(img, x, 25, wood[0])
        else:
            c_top = wood[6] if x < 10 else (wood[5] if x < 21 else wood[4])
            c_bot = wood[4] if x < 10 else (wood[3] if x < 21 else wood[2])
            put_px(img, x, 24, c_top)
            put_px(img, x, 25, c_bot)
    for x in range(2, 30):
        put_px(img, x, 26, wood[0])

    # Three low pallet runner blocks (y = 26..28) with recessed fork tunnels between them
    blocks = [(3, 7), (13, 18), (24, 28)]
    for x in range(3, 29):
        in_block = False
        for bx0, bx1 in blocks:
            if bx0 <= x <= bx1:
                in_block = True
                for y in range(26, 29):
                    if x in (bx0, bx1) or y == 28:
                        put_px(img, x, y, wood[0])
                    else:
                        put_px(img, x, y, wood[4] if (x == bx0 + 1 and bx0 < 20) else wood[3] if x < 22 else wood[2])
                break
        if not in_block:
            put_px(img, x, 27, sh_inner)
            put_px(img, x, 28, sh_inner)

    # 3. Helper to render one 3D 3/4 top-down firm wedge cushion
    def render_wedge(x0, x1, y_top_fn, y_bot_fn, ramp, depth=5, thick_left=True, tufts=False):
        # Build front face and foreshortened 3/4 top plane
        front_px = set()
        top_px = set()

        for x in range(x0, x1 + 1):
            yt = y_top_fn(x)
            yb = y_bot_fn(x)
            for y in range(yt, yb + 1):
                front_px.add((x, y))

        # 1-point 3/4 top plane receding upward by `depth` px and inward by 2 px on each end
        for step in range(1, depth + 1):
            frac = step / float(depth)
            xb0 = int(round(x0 + frac * 2.0))
            xb1 = int(round(x1 - frac * 2.0))
            for xb in range(xb0, xb1 + 1):
                # Map back x to corresponding front x for accurate sloped top surface
                denom = max(1, xb1 - xb0)
                u = (xb - xb0) / float(denom)
                xf = x0 + u * (x1 - x0)
                yt_interp = int(round(y_top_fn(xf))) - step
                # Fill any 1px vertical step gaps so top plane is solid
                top_px.add((xb, yt_interp))
                if step < depth:
                    top_px.add((xb, yt_interp + 1))

        top_only = top_px - front_px
        all_px = top_only | front_px

        # Render 3/4 top plane
        for (x, y) in sorted(top_only):
            is_outer = any(
                (x + nx, y + ny) not in all_px
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outer:
                put_px(img, x, y, ramp[0])
            else:
                # Top-left directional lighting across broad sloped cushion surface
                u = (x - x0) / float(max(1, x1 - x0))
                if u < 0.35:
                    c = ramp[4]
                elif u < 0.78:
                    c = ramp[4] if (x + y) % 5 != 0 else ramp[3]
                else:
                    c = ramp[3]
                # Extra rim light along back-left top edge
                if (x, y - 1) in top_only and (x, y - 2) not in all_px and u < 0.55:
                    c = ramp[5]
                put_px(img, x, y, c)

        # Optional subtle upholstery tuft dimples on exposed top plane
        if tufts:
            for tx, ty in ((9, 6), (16, 8)):
                if (tx, ty) in top_only:
                    put_px(img, tx, ty, ramp[2])
                    if (tx + 1, ty) in top_only:
                        put_px(img, tx + 1, ty, ramp[5])

        # Render front triangular wedge face + piped ridge seam
        for (x, y) in sorted(front_px):
            yt = y_top_fn(x)
            yb = y_bot_fn(x)
            if x in (x0, x1) or y == yb:
                put_px(img, x, y, ramp[0])
            elif y == yt:
                # Piped seam between top plane and front wedge face
                if (x, y - 1) not in all_px:
                    put_px(img, x, y, ramp[0])
                else:
                    u = (x - x0) / float(max(1, x1 - x0))
                    put_px(img, x, y, ramp[5] if u < 0.62 else ramp[4])
            else:
                # Firm cushion front volume shaded top-to-bottom and left-to-right
                u = (x - x0) / float(max(1, x1 - x0))
                v = (y - yt) / float(max(1, yb - yt))
                # Vertical welted corner seam 1px inside the thick butt end
                if (thick_left and x == x0 + 1) or (not thick_left and x == x1 - 1):
                    c = ramp[4] if thick_left else ramp[2]
                elif v < 0.42 and u < 0.55:
                    c = ramp[3]
                elif v < 0.75 and u < 0.80:
                    c = ramp[2]
                else:
                    c = ramp[1]
                put_px(img, x, y, c)

    # Cushion 1 (Bottom): BLUE, thick end on LEFT (x=3..25), sits on pallet (y=23)
    def y_top1(x):
        return int(round(18.0 + max(0.0, (x - 5.0) / 20.0) * 3.0))

    def y_bot1(x):
        return 23

    render_wedge(3, 25, y_top1, y_bot1, blue, depth=5, thick_left=True, tufts=False)

    # Shade Cushion 1's exposed left sawtooth notch shelf under Cushion 3's overhang
    for nx in range(4, 7):
        for ny in range(14, 18):
            if img.getpixel((nx, ny)) in (blue[3], blue[4], blue[5]):
                put_px(img, nx, ny, blue[1] if nx >= 5 else blue[2])

    # Cushion 2 (Middle): OCHRE, thin end on LEFT (x=6), thick end jutting out on RIGHT (x=29)
    def y_top2(x):
        return int(round(16.0 - max(0.0, (x - 7.0) / 22.0) * 2.2))

    def y_bot2(x):
        if x <= 25:
            return y_top1(x)
        # Firm thick ochre overhang jutting 4px past Cushion 1 on right
        return 20 if x >= 28 else 21

    render_wedge(6, 29, y_top2, y_bot2, ochre, depth=5, thick_left=False, tufts=False)
    # Tuft dimple on Cushion 2's exposed right ochre top plane
    if img.getpixel((26, 11)) in (ochre[3], ochre[4]):
        put_px(img, 26, 11, ochre[2])
        put_px(img, 27, 11, ochre[5])

    # Cushion 3 (Top): BLUE, thick end jutting out on LEFT (x=3), thin end on RIGHT (x=24)
    def y_top3(x):
        return int(round(8.0 + max(0.0, (x - 5.0) / 19.0) * 4.0))

    def y_bot3(x):
        if x >= 6:
            return y_top2(x)
        # Firm thick blue overhang jutting 3px past Cushion 2 on left (creates crisp left V-notch y=15..17)
        return 14 if x <= 4 else 15

    render_wedge(3, 24, y_top3, y_bot3, blue, depth=5, thick_left=True, tufts=True)

    return img


def draw_poppy_seed_bagels():
    """
    fa-market-poppy-seed-bagels (32x32):
    Three thick brown ring loaves lean together in a wide red cloth sling,
    with the foremost hole fully visible and the knotted carrying loop
    rising above the stack.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    red = PAL["red"]
    bread = PAL["floorwood"]
    seed_dark = PAL["ink"][0]
    seed_mid = PAL["ink"][1]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Ground contact shadow under wide red cloth sling
    for y in range(27, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.5) ** 2 + ((y - 28.6) / 2.0) ** 2
            if d <= 0.60:
                put_px(img, x, y, sh_inner)
            elif d <= 1.0:
                put_px(img, x, y, sh_outer)

    # 2. Knotted carrying loop rising above the stack (y = 1..10) + rear sling cradle
    # Carrying loop arch with open transparent center hole at x=15..16, y=4..6
    loop_px = {}
    for y in range(1, 8):
        for x in range(12, 20):
            if y == 1 and 14 <= x <= 17:
                loop_px[(x, y)] = red[0]
            elif y == 2 and 13 <= x <= 18:
                if x in (13, 18):
                    loop_px[(x, y)] = red[0]
                else:
                    loop_px[(x, y)] = red[5] if x <= 15 else red[3]
            elif y == 3 and 12 <= x <= 19:
                if x in (12, 19) or x in (15, 16):
                    loop_px[(x, y)] = red[0]
                elif x <= 14:
                    loop_px[(x, y)] = red[4]
                else:
                    loop_px[(x, y)] = red[3]
            elif 4 <= y <= 6 and 12 <= x <= 19:
                if x in (15, 16):
                    continue  # Open hole through carrying loop
                elif x in (12, 14, 17, 19):
                    loop_px[(x, y)] = red[0]
                elif x == 13:
                    loop_px[(x, y)] = red[4] if y <= 5 else red[3]
                elif x == 18:
                    loop_px[(x, y)] = red[2] if y <= 5 else red[1]
            elif y == 7 and 12 <= x <= 19:
                if x in (12, 19) or x in (15, 16):
                    loop_px[(x, y)] = red[0]
                elif x <= 14:
                    loop_px[(x, y)] = red[3]
                else:
                    loop_px[(x, y)] = red[2]

    for (x, y), c in loop_px.items():
        put_px(img, x, y, c)

    # Plump gathered cloth knot at y = 7..10, x = 11..20
    knot_rows = {
        7: [(12, 0), (13, 4), (14, 5), (15, 0), (16, 0), (17, 3), (18, 2), (19, 0)],
        8: [(11, 0), (12, 4), (13, 5), (14, 4), (15, 3), (16, 4), (17, 3), (18, 2), (19, 1), (20, 0)],
        9: [(11, 0), (12, 3), (13, 2), (14, 1), (15, 3), (16, 4), (17, 2), (18, 1), (19, 1), (20, 0)],
        10: [(12, 0), (13, 2), (14, 2), (15, 1), (16, 2), (17, 1), (18, 1), (19, 0)],
    }
    for y, cols in knot_rows.items():
        for x, idx in cols:
            put_px(img, x, y, red[idx])

    # Rear cloth sling straps sweeping down from knot behind the three ring loaves
    rear_sling = set()
    for y in range(9, 25):
        t = (y - 9) / 15.0
        hw = int(round(3.5 + t * 9.5))
        xl = max(3, int(round(15.5 - hw)))
        xr = min(28, int(round(15.5 + hw)))
        for x in range(xl, xr + 1):
            rear_sling.add((x, y))

    for (x, y) in sorted(rear_sling):
        if y <= 10 and 11 <= x <= 20:
            continue
        is_edge = any(
            (x + nx, y + ny) not in rear_sling and y + ny >= 10
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, red[0])
        else:
            # Deep shaded red cloth interior visible through foremost bagel hole & behind loaves
            if 12 <= x <= 19 and 13 <= y <= 21:
                put_px(img, x, y, red[0] if x >= 16 or y <= 18 else red[1])
            elif x < 12:
                put_px(img, x, y, red[3] if x <= 7 else red[2])
            else:
                put_px(img, x, y, red[2] if x >= 24 else red[1])

    # 3. Three thick brown ring loaves leaning together (torus surface normal shading + poppy seeds)
    def draw_ring_loaf(cx, cy, rcx, rcy, rt, seed_id, full_hole=False):
        angles = [2.0 * math.pi * i / 72.0 for i in range(72)]
        pts = [(cx + rcx * math.cos(a), cy + rcy * math.sin(a)) for a in angles]

        loaf_px = {}
        for y in range(int(math.floor(cy - rcy - rt - 1)), int(math.ceil(cy + rcy + rt + 2))):
            for x in range(int(math.floor(cx - rcx - rt - 1)), int(math.ceil(cx + rcx + rt + 2))):
                best_d2 = 999.0
                best_dx = 0.0
                best_dy = 0.0
                for px, py in pts:
                    ddx = x - px
                    ddy = y - py
                    d2 = ddx * ddx + ddy * ddy
                    if d2 < best_d2:
                        best_d2 = d2
                        best_dx = ddx
                        best_dy = ddy
                dist = math.sqrt(best_d2)
                if dist <= rt:
                    loaf_px[(x, y)] = (best_dx / rt, best_dy / rt, dist)

        # Guarantee crisp unobstructed center hole on foremost ring loaf
        if full_hole:
            for hy in range(17, 20):
                for hx in range(14, 18):
                    loaf_px.pop((hx, hy), None)

        interior_candidates = []
        for (x, y), (nx, ny, dist) in sorted(loaf_px.items()):
            is_edge = any(
                (x + ox, y + oy) not in loaf_px
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put_px(img, x, y, bread[0])
            else:
                nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
                # Top-left key light for glossy golden-brown baked dough crust
                dot = -0.52 * nx - 0.58 * ny + 0.63 * nz
                if dot > 0.77:
                    c = bread[5]
                elif dot > 0.52:
                    c = bread[4]
                elif dot > 0.22:
                    c = bread[3]
                elif dot > -0.10:
                    c = bread[2]
                else:
                    c = bread[1]
                put_px(img, x, y, c)
                if dot > 0.05:
                    interior_candidates.append((x, y, dot))

        # Deterministic scattered poppy seeds across the upper crust (avoiding clumping)
        rng = random.Random(seed_id)
        rng.shuffle(interior_candidates)
        placed_seeds = []
        target_seeds = 14 if full_hole else 9
        for sx, sy, dot in interior_candidates:
            if len(placed_seeds) >= target_seeds:
                break
            if all(abs(sx - px) + abs(sy - py) >= 2 for px, py in placed_seeds):
                # Keep foremost hole rim extra clean so hole reads effortlessly
                if full_hole and 13 <= sx <= 18 and 16 <= sy <= 20:
                    continue
                put_px(img, sx, sy, seed_dark if dot < 0.58 else seed_mid)
                placed_seeds.append((sx, sy))

        # On foremost hole, add 1px inner upper-dough wall inside top row of hole for 3D depth
        if full_hole:
            for hx in range(14, 18):
                put_px(img, hx, 17, red[0] if hx in (15, 16) else bread[0])
                put_px(img, hx, 18, red[0] if hx >= 16 else red[1])
                put_px(img, hx, 19, red[1] if hx <= 15 else red[0])

    # Back-left and back-right leaning ring loaves
    draw_ring_loaf(cx=9.7, cy=15.7, rcx=3.8, rcy=3.2, rt=2.45, seed_id=301, full_hole=False)
    draw_ring_loaf(cx=21.3, cy=15.7, rcx=3.8, rcy=3.2, rt=2.45, seed_id=302, full_hole=False)
    # Foremost ring loaf leaning in front with its center hole (x=14..17, y=17..19) fully visible
    draw_ring_loaf(cx=15.5, cy=18.2, rcx=4.65, rcy=4.05, rt=2.48, seed_id=303, full_hole=True)

    # 4. Wide red cloth sling cradling the bottom and outer sides of the three loaves
    # Dips cleanly to y=24 across the center so the foremost loaf's lower dough ring (y=20..23)
    # and open hole (y=17..19) remain 100% visible!
    front_sling = set()
    top_lip_y = {}
    for x in range(3, 29):
        dx = abs(x - 15.5)
        # Outer flanks wrap up to y=14 at x=3,28; center hammock dips to y=24 across x=11..20
        if dx >= 10.5:
            yt = int(round(14.0 + (12.5 - dx) * 1.5))
        elif dx >= 5.5:
            yt = int(round(24.0 - ((dx - 5.5) / 5.0) ** 1.4 * 7.0))
        else:
            yt = 24

        yb = int(round(28.2 - (dx / 12.8) ** 2.0 * 6.8))
        if dx >= 11.5:
            yb = min(yb, 22)
        if yt <= yb:
            top_lip_y[x] = yt
            for y in range(yt, yb + 1):
                front_sling.add((x, y))

    for (x, y) in sorted(front_sling):
        is_edge = any(
            (x + ox, y + oy) not in front_sling
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, red[0])
        else:
            # Wide pleated red cloth folds following the catenary sling curve
            sag = 4.2 * (1.0 - ((x - 15.5) / 12.0) ** 2)
            fold_phase = (y - sag)
            is_upper_lip = (y == top_lip_y.get(x, 99) + 1)

            if is_upper_lip and x < 21:
                c = red[5] if x < 11 else red[4]
            elif x < 10:
                c = red[4] if int(round(fold_phase)) % 3 != 0 else red[3]
            elif x < 20:
                rem = int(round(fold_phase)) % 3
                if rem == 0:
                    c = red[2]
                elif rem == 1:
                    c = red[4] if x < 16 else red[3]
                else:
                    c = red[3]
            else:
                c = red[2] if int(round(fold_phase)) % 3 != 0 else red[1]

            # Deep under-curve shade near bottom border of cloth sling
            if (x, y + 2) not in front_sling and x >= 11:
                c = red[1]
            put_px(img, x, y, c)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-cork-slipper-bin": draw_cork_slipper_bin(),
        "fa-market-wedge-pillow-stack": draw_wedge_pillow_stack(),
        "fa-market-poppy-seed-bagels": draw_poppy_seed_bagels(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()