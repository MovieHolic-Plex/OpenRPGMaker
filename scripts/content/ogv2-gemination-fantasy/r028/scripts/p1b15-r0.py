import sys
import os
import math
import random
from pathlib import Path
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_copper_bathtub_cargo():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Contact shadow under timber skid
    sh1 = P["asphalt"][0]
    sh2 = P["asphalt"][1]
    fill_ellipse(img, 24.0, 28.5, 22.0, 2.8, sh2)
    fill_ellipse(img, 24.0, 28.2, 20.0, 2.2, sh1)

    # Timber skid (2 transverse runners + 3 longitudinal planks)
    wd = P["wood"]
    cd = P["cedar"]

    # Skid transverse runners (sticking out front/bottom)
    for rx in (10, 34):
        d.rectangle([rx, 26, rx + 4, 29], fill=wd[0])
        d.rectangle([rx + 1, 26, rx + 3, 28], fill=wd[3])
        put_px(img, rx + 1, 26, wd[4])
        put_px(img, rx + 3, 28, wd[1])

    # Longitudinal skid frame / pallet deck
    # Back/top visible corners of timber skid
    d.rectangle([3, 21, 44, 27], fill=wd[0])
    # Top face of skid planks (y=22..23)
    d.rectangle([4, 22, 43, 23], fill=cd[3])
    for x in range(4, 44):
        if x < 16:
            put_px(img, x, 22, cd[4])
        elif x > 35:
            put_px(img, x, 23, cd[2])
    # Front face of skid plank (y=24..26)
    for x in range(4, 44):
        c_top = wd[4] if x < 26 else wd[3]
        c_bot = wd[2] if x < 28 else wd[1]
        put_px(img, x, 24, c_top)
        put_px(img, x, 25, wd[3] if x < 20 else wd[2])
        put_px(img, x, 26, c_bot)
    # Wood grain details & nail heads on skid front
    for gx in (8, 15, 22, 29, 38):
        put_px(img, gx, 25, wd[1])
        put_px(img, gx + 1, 25, wd[1])
    for nx in (12, 36):
        put_px(img, nx, 25, P["steel"][1])
        put_px(img, nx, 24, wd[5])

    # Outer (bottom) copper bathtub body: bulging oval basin sitting on skid
    cp = P["orange"]
    cp_alt = P["aka"]
    cx_b, rx_b = 23.5, 19.5

    # Bulging tub profile from y=10 (under lower rim) down to y=25
    for y in range(10, 26):
        # Taper softly toward the bottom base while keeping a rounded belly
        t = (y - 10) / 15.0  # 0 at top, 1 at base
        bulge = 1.0 + 0.04 * math.sin(t * math.pi) - 0.14 * (t ** 1.7)
        row_rx = rx_b * bulge
        # Slight vertical curve at bottom so oval floor sits smoothly
        for x in range(2, 46):
            dx = (x - cx_b) / row_rx
            # Bottom oval contour cutoff
            y_floor = 21.8 + 3.4 * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            if abs(dx) <= 1.0 and y <= y_floor:
                is_edge = (abs(dx) > 0.93) or (y + 1 > y_floor) or (y == 10)
                if is_edge:
                    put_px(img, x, y, cp[0])
                else:
                    # Smooth copper metallic shading: top-left specular band, warm core, dark right/bottom
                    nx_norm = dx
                    ny_norm = (y - 14.0) / 11.0
                    light = -0.68 * nx_norm - 0.42 * ny_norm
                    # Metallic reflection bands
                    if -0.62 < dx < -0.26 and y < 22:
                        shade = cp[5] if (-0.48 < dx < -0.36 and y < 19) else cp[4]
                    elif light > 0.15:
                        shade = cp[4]
                    elif light > -0.10:
                        shade = cp[3]
                    elif light > -0.35:
                        shade = cp[2]
                    else:
                        shade = cp[1]
                    # Subtle hammered patina / warm undertone near belly shadow
                    if shade == cp[2] and (x + y) % 5 == 0 and y > 18:
                        shade = cp_alt[3]
                    put_px(img, x, y, shade)

    # Lower tub rolled rim (oval ring centered around cx=23.5, cy=10.5, rx=20.5, ry=5.2)
    rcx1, rcy1, rrx1, rry1 = 23.5, 10.5, 20.5, 5.2
    for y in range(4, 18):
        for x in range(1, 47):
            dx = (x - rcx1) / rrx1
            dy = (y - rcy1) / rry1
            dist = math.sqrt(dx * dx + dy * dy)
            if dist <= 1.03:
                if dist >= 0.94:
                    put_px(img, x, y, cp[0])
                elif dist >= 0.74:
                    # Rolled copper rim cross-section
                    if dy > 0.2:
                        # Front lip of lower rim
                        if -0.65 < dx < -0.20:
                            c = cp[5] if dist < 0.86 else cp[4]
                        elif dx < 0.25:
                            c = cp[4] if dist < 0.85 else cp[3]
                        elif dx < 0.65:
                            c = cp[3] if dist < 0.84 else cp[2]
                        else:
                            c = cp[1]
                    else:
                        c = cp[4] if dx < 0 else cp[2]
                    put_px(img, x, y, c)
                else:
                    # Inner shadow between lower tub and upper nested tub
                    put_px(img, x, y, cp[0] if dy < 0 else cp[1])
    # Clean crisp underside outline of lower rolled rim on front face
    for x in range(4, 44):
        dx = (x - rcx1) / rrx1
        if abs(dx) <= 0.96:
            y_rim_bot = int(round(rcy1 + rry1 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            put_px(img, x, y_rim_bot, cp[0])
            if abs(dx) < 0.88:
                put_px(img, x, y_rim_bot - 1, cp[4] if dx < -0.15 else (cp[3] if dx < 0.4 else cp[2]))

    # Upper nested copper bathtub (offset slightly up and right/left for clear nested offset rims!)
    # Offset center cx=24.5, cy=7.2 so both rolled rims and deep oval interior read unmistakably
    rcx2, rcy2, rrx2, rry2 = 24.2, 7.2, 19.2, 5.2
    # Short visible outer wall of upper tub dropping into lower tub (y=7..12)
    for y in range(7, 13):
        for x in range(4, 44):
            dx = (x - rcx2) / (rrx2 - 0.8)
            dy_low = (y - rcy1) / (rry1 * 0.82)
            dx_low = (x - rcx1) / (rrx1 * 0.88)
            if abs(dx) <= 1.0 and (dx_low * dx_low + dy_low * dy_low) < 0.95:
                y_rim2 = rcy2 + rry2 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - rcx2) / rrx2) ** 2)))
                if y >= y_rim2 - 0.5:
                    if abs(dx) > 0.92:
                        put_px(img, x, y, cp[0])
                    elif dx < -0.25:
                        put_px(img, x, y, cp[4])
                    elif dx < 0.3:
                        put_px(img, x, y, cp[3])
                    else:
                        put_px(img, x, y, cp[1])

    # Upper tub rolled rim + deep interior copper basin (3/4 top plane ~35% height)
    for y in range(1, 14):
        for x in range(3, 45):
            dx = (x - rcx2) / rrx2
            dy = (y - rcy2) / rry2
            dist = math.sqrt(dx * dx + dy * dy)
            if dist <= 1.03:
                if dist >= 0.93:
                    put_px(img, x, y, cp[0])
                elif dist >= 0.72:
                    # Rolled rim of top nested tub
                    ang_light = -0.6 * dx - 0.5 * dy
                    if ang_light > 0.25:
                        c = cp[5]
                    elif ang_light > -0.05:
                        c = cp[4]
                    elif ang_light > -0.35:
                        c = cp[3]
                    else:
                        c = cp[2]
                    # Specular gleam on top-left and front-left lip
                    if (-0.75 < dx < -0.25 and dy < -0.2) or (-0.55 < dx < -0.15 and dy > 0.55):
                        c = cp[5]
                    put_px(img, x, y, c)
                elif dist >= 0.65:
                    # Inner rim lip edge
                    put_px(img, x, y, cp[0] if dy < 0.2 else cp[1])
                else:
                    # Inside basin of top tub: shaded concave copper interior!
                    # Light hits the far-right/bottom-right inner wall from top-left; near-left inner wall is in shadow
                    in_light = 0.55 * dx + 0.60 * dy
                    if dy < -0.28 and dx < 0.15:
                        c = cp[0]
                    elif in_light < -0.18:
                        c = cp[1]
                    elif in_light < 0.10:
                        c = cp[2]
                    elif in_light < 0.32:
                        c = cp[3]
                    else:
                        c = cp[4]
                    # Drain / riveted seam detail on tub floor
                    if abs(x - 31) <= 1 and y == 8:
                        c = P["steel"][1] if x == 31 else cp[1]
                    put_px(img, x, y, c)

    # Ensure crisp outer outline around front lip of upper nested rim
    for x in range(6, 43):
        dx = (x - rcx2) / rrx2
        if abs(dx) <= 0.94:
            yb = int(round(rcy2 + rry2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            put_px(img, x, yb, cp[0])

    # Copper rivet seam along outer tub center-right side for harbor craftsmanship detail
    for ry_riv in (16, 19, 22):
        put_px(img, 29, ry_riv, cp[4])
        put_px(img, 30, ry_riv, cp[1])

    # Two broad cargo straps crossing over the nested rims and bulging front down to the skid
    # Dark leather / heavy harbor canvas straps (using darkwood / cha / steel buckles)
    st = P["cha"]
    mt = P["steel"]
    for sx_base in (14, 32):
        # Top section hooking from far rim across inside basin and over front rims
        # Far anchor on back rim
        back_x = sx_base + (1 if sx_base < 24 else -1)
        for y in range(2, 6):
            put_px(img, back_x - 1, y, st[0])
            put_px(img, back_x, y, st[4] if y < 4 else st[2])
            put_px(img, back_x + 1, y, st[3] if y < 4 else st[1])
            put_px(img, back_x + 2, y, st[0])

        # Dipping slightly across basin interior & climbing over both front rolled rims (y=6..14)
        # And wrapping tightly down the bulging front to the timber skid (y=14..26)
        for y in range(6, 27):
            # Subtle curve following tub bulge!
            if y < 12:
                curve_x = sx_base
            elif y < 22:
                bulge_shift = -1 if sx_base < 24 else 1
                curve_x = sx_base + (bulge_shift if 14 <= y <= 20 else 0)
            else:
                curve_x = sx_base

            # 4px wide broad strap (1px dark outline each side + 2px textured strap body)
            put_px(img, curve_x - 1, y, st[0])
            put_px(img, curve_x + 2, y, st[0])

            if y in (10, 11, 13, 14):
                # Highlight where strap bends over the two rolled rims
                c1, c2 = st[6], st[5]
            elif y < 10:
                # Inside basin shadow
                c1, c2 = st[3], st[2]
            elif y > 22:
                # Tucked down onto skid frame
                c1, c2 = st[3], st[1]
            else:
                # Across bulging front face
                c1 = st[5] if sx_base < 24 else st[4]
                c2 = st[4] if sx_base < 24 else st[3]
                if y % 2 == 0:
                    c2 = st[3] if sx_base < 24 else st[2]
            put_px(img, curve_x, y, c1)
            put_px(img, curve_x + 1, y, c2)

        # Heavy metal tension buckle on the front face (around y=17..19)
        bx = sx_base + (-1 if sx_base < 24 else 1)
        d.rectangle([bx - 1, 17, bx + 2, 19], fill=mt[0])
        put_px(img, bx - 1, 17, mt[5])
        put_px(img, bx, 17, mt[6])
        put_px(img, bx + 1, 17, mt[4])
        put_px(img, bx - 1, 18, mt[4])
        put_px(img, bx + 2, 18, mt[2])
        put_px(img, bx, 19, mt[3])
        put_px(img, bx + 1, 19, mt[2])
        # Anchor bracket at skid bottom
        put_px(img, sx_base, 26, mt[1])
        put_px(img, sx_base + 1, 26, mt[3])

    return img


def draw_citrus_sapling_cargo():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    rng = random.Random(4207)

    # Contact shadow at base (y=42..46)
    sh1 = P["asphalt"][0]
    sh2 = P["asphalt"][1]
    fill_ellipse(img, 16.0, 44.2, 11.2, 2.5, sh2)
    fill_ellipse(img, 16.0, 44.0, 9.2, 1.9, sh1)

    # Round root ball wrapped in tan burlap sacking (y=29..44, x=6..25)
    sk = P["cream"]
    st = P["straw"]
    wd = P["wood"]
    rp = P["cedar"]

    bcx, bcy, brx, bry = 15.5, 36.8, 9.8, 7.4
    for y in range(29, 45):
        for x in range(5, 27):
            dx = (x - bcx) / brx
            dy = (y - bcy) / bry
            # Flatten very bottom slightly where heavy root ball rests on dock
            if dy > 0.72:
                dy = 0.72 + (dy - 0.72) * 1.45
            dist = math.sqrt(dx * dx + dy * dy)
            if dist <= 1.0:
                if dist > 0.89:
                    put_px(img, x, y, sk[0])
                else:
                    # Spherical 3/4 lighting from top-left + woven burlap cross-hatch texture
                    light = -0.58 * dx - 0.55 * dy
                    weave = ((x + y) % 2 == 0)
                    if light > 0.35:
                        c = sk[5] if weave else sk[4]
                    elif light > 0.08:
                        c = sk[4] if weave else sk[3]
                    elif light > -0.22:
                        c = sk[3] if weave else sk[2]
                    else:
                        c = sk[2] if weave else sk[1]
                    # Burlap crease folds radiating from gathered neck
                    if y < 34 and x in (11, 14, 18, 20):
                        c = sk[1] if dx > 0 else sk[2]
                    put_px(img, x, y, c)

    # Gathered sacking collar / flared pleats around the trunk (y=25..31, x=9..22)
    # In 3/4 view we see the ruffled burlap top crown around the emerging trunk!
    collar_pts = [
        (10, 27), (12, 26), (14, 27), (16, 26), (18, 26), (20, 27), (21, 28)
    ]
    for y in range(26, 32):
        # Gathered waist narrows around y=29, flares up at y=26..28
        half_w = 5.5 if y < 28 else (4.6 if y == 29 else 5.8)
        for x in range(int(15.5 - half_w), int(15.5 + half_w) + 1):
            dx = (x - 15.5) / half_w
            if abs(dx) >= 0.84 or y == 26:
                put_px(img, x, y, sk[0])
            else:
                pleat = (x % 3 == 0)
                if y <= 27:
                    c = sk[5] if dx < 0 else sk[4]
                elif pleat:
                    c = sk[1] if dx > 0 else sk[2]
                else:
                    c = sk[4] if dx < -0.1 else (sk[3] if dx < 0.35 else sk[2])
                put_px(img, x, y, c)
    # Ruffled burlap crown tips around trunk base
    for px_tip, py_tip in [(10, 26), (12, 25), (19, 25), (21, 26)]:
        put_px(img, px_tip, py_tip, sk[0])
        put_px(img, px_tip, py_tip + 1, sk[4] if px_tip < 16 else sk[3])
    # Dark interior hollow of sack mouth right around trunk
    for x in range(13, 19):
        put_px(img, x, 27, wd[0])

    # Crossed cargo rope binding the root ball:
    # 1) Neck cinch rope loop around y=29..30
    for x in range(10, 22):
        y_cinch = 29 if (12 <= x <= 19) else 28
        put_px(img, x, y_cinch, rp[0])
        put_px(img, x, y_cinch + 1, st[4] if x < 16 else st[2])
        put_px(img, x, y_cinch + 2, rp[0])

    # 2) Prominent X-crossed rope across the front face of the root ball (y=31..43)
    # Diagonal A: top-left (9, 32) -> bottom-right (22, 42)
    # Diagonal B: top-right (22, 32) -> bottom-left (9, 42)
    for step in range(28):
        t = step / 27.0
        xa = int(round(9 + t * 13))
        ya = int(round(32 + t * 10))
        put_px(img, xa, ya - 1, rp[1])
        put_px(img, xa, ya, st[4] if xa < 17 else st[3])
        put_px(img, xa, ya + 1, rp[0])

    for step in range(28):
        t = step / 27.0
        xb = int(round(22 - t * 13))
        yb = int(round(32 + t * 10))
        put_px(img, xb, yb - 1, rp[1])
        put_px(img, xb, yb, st[5] if xb < 16 else st[3])
        put_px(img, xb, yb + 1, rp[0])

    # Center knot where ropes cross on front (x=15..16, y=36..38)
    for ky in range(36, 39):
        for kx in range(14, 18):
            if kx in (14, 17) or ky in (36, 38):
                put_px(img, kx, ky, rp[0])
            else:
                put_px(img, kx, ky, st[5] if (kx == 15 and ky == 37) else st[3])
    put_px(img, 15, 36, st[4])
    put_px(img, 16, 37, st[4])

    # Side vertical harness straps hugging root ball edges for extra volume read
    for y in range(34, 41):
        put_px(img, 7, y, st[3])
        put_px(img, 8, y, rp[1])
        put_px(img, 23, y, rp[0])
        put_px(img, 24, y, st[2])

    # Sturdy short woody lemon tree trunk emerging from gathered sack (y=19..28, x=14..17)
    for y in range(19, 28):
        w_off = 1 if y > 25 else 0
        x_left = 14 - w_off
        x_right = 17 + w_off
        put_px(img, x_left, y, wd[0])
        put_px(img, x_right, y, wd[0])
        for x in range(x_left + 1, x_right):
            if x == x_left + 1:
                put_px(img, x, y, wd[5] if y > 22 else wd[4])
            elif x == x_left + 2:
                put_px(img, x, y, wd[3])
            else:
                put_px(img, x, y, wd[2])
    # Forking lower branches into canopy (visible under leaves)
    for bx, by, bc in [
        (13, 20, wd[0]), (12, 19, wd[4]), (13, 19, wd[3]), (11, 18, wd[0]),
        (18, 20, wd[0]), (19, 19, wd[2]), (18, 19, wd[3]), (20, 18, wd[0])
    ]:
        put_px(img, bx, by, bc)

    # Lush citrus foliage canopy in 3/4 view (y=2..22, x=3..28)
    # Composed of overlapping leaf clusters so top plane is bright & sunlit, bottom skirt shaded
    fl = P["foliage"]
    clusters = [
        # Back/lower shadow clusters
        (10.0, 15.5, 6.8, 5.2, -0.2),
        (21.5, 15.5, 6.8, 5.2, -0.3),
        (16.0, 17.0, 7.5, 4.8, -0.25),
        # Mid-canopy full clusters
        (8.5, 11.5, 6.0, 5.2, 0.05),
        (23.0, 11.8, 6.0, 5.2, -0.1),
        (16.0, 12.0, 8.2, 6.2, 0.0),
        # Upper/top-plane sunlit clusters (clearly visible 3/4 crown!)
        (12.5, 7.2, 6.5, 4.8, 0.30),
        (19.5, 7.8, 6.2, 4.6, 0.15),
        (15.5, 5.8, 6.0, 4.0, 0.38),
    ]

    canopy_mask = {}
    for cx, cy, rx, ry, bias in clusters:
        for y in range(1, 24):
            for x in range(2, 30):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # Add organic leaf-tip scallops around perimeter
                angle = math.atan2(dy, dx)
                scallop = 1.0 + 0.09 * math.sin(angle * 7.0 + cx)
                dist = math.sqrt(dx * dx + dy * dy) / scallop
                if dist <= 1.0:
                    # Local cluster normal + global canopy top-left light
                    loc_l = -0.45 * dx - 0.55 * dy + bias
                    glob_l = -0.35 * ((x - 15.5) / 12.5) - 0.55 * ((y - 11.5) / 10.0)
                    val = 0.55 * loc_l + 0.45 * glob_l
                    if (x, y) not in canopy_mask or bias >= canopy_mask[(x, y)][1]:
                        canopy_mask[(x, y)] = (val, bias)

    # Render canopy pixels with dark foliage[0] outline and 5 rich leaf tones + individual leaf clusters
    for (x, y), (val, _) in canopy_mask.items():
        # Check 4-neighbors for outline
        is_border = any((x + dx, y + dy) not in canopy_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_border:
            # Top-left rim uses foliage[1] or foliage[0], darker bottom-right uses foliage[0]
            put_px(img, x, y, fl[1] if (x < 15 and y < 8) else fl[0])
        else:
            # Leaf texture dither pattern simulating pointed citrus leaves
            leaf_tex = 0.10 if ((x * 3 + y * 5) % 4 == 0) else (-0.08 if ((x + y * 2) % 5 == 0) else 0.0)
            v = val + leaf_tex
            if v > 0.42:
                c = fl[6]
            elif v > 0.20:
                c = fl[5]
            elif v > -0.02:
                c = fl[4]
            elif v > -0.24:
                c = fl[3]
            elif v > -0.42:
                c = fl[2]
            else:
                c = fl[1]
            put_px(img, x, y, c)

    # Carve subtle leaf-cluster separations inside canopy so it looks crisp and leafy, not a smooth blob
    leaf_creases = [
        (11, 10), (12, 11), (18, 9), (19, 10), (14, 14), (15, 15),
        (9, 14), (21, 13), (22, 14), (15, 8), (16, 8)
    ]
    for lx, ly in leaf_creases:
        if (lx, ly) in canopy_mask:
            put_px(img, lx, ly, fl[2] if ly < 11 else fl[1])
            if (lx - 1, ly - 1) in canopy_mask and ly < 13:
                put_px(img, lx - 1, ly - 1, fl[5] if lx < 18 else fl[4])

    # Three large, unmistakable bright yellow lemons nestled in the canopy!
    # Each lemon ~6x5 or 5x6 px oval with characteristic pointed citrus nipple tip, dark warm outline, & glossy highlight
    yl = P["yellow"]
    lemons = [
        # (center_x, center_y, rx, ry, tip_dir_x)
        (9.5, 13.5, 3.2, 2.7, -1),    # Left lower-front large lemon
        (16.5, 9.0, 3.1, 2.6, 1),     # Upper center-front large lemon
        (22.2, 14.5, 3.2, 2.7, 1),    # Right front large lemon
    ]

    for lcx, lcy, lrx, lry, tip_dx in lemons:
        # Small dark leaf pocket shadow right behind/under the lemon
        fill_ellipse(img, lcx + 0.4, lcy + 0.6, lrx + 0.5, lry + 0.5, fl[0])

        pts_lemon = set()
        for y in range(int(lcy - lry - 2), int(lcy + lry + 3)):
            for x in range(int(lcx - lrx - 2), int(lcx + lrx + 3)):
                dx = (x - lcx) / lrx
                dy = (y - lcy) / lry
                if dx * dx + dy * dy <= 1.0:
                    pts_lemon.add((x, y))
        # Characteristic pointed lemon tip (umbonal nipple) at one end
        tip_x = int(round(lcx + tip_dx * (lrx + 0.4)))
        tip_y = int(round(lcy + 0.5))
        pts_lemon.add((tip_x, tip_y))

        for (x, y) in pts_lemon:
            is_edge = any((x + dx, y + dy) not in pts_lemon for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            dx = (x - lcx) / lrx
            dy = (y - lcy) / lry
            if is_edge:
                # Outline with yellow[0] (dark warm brown-gold) or yellow[1] on upper-left edge
                put_px(img, x, y, yl[1] if (dx < -0.2 and dy < -0.2) else yl[0])
            else:
                light = -0.62 * dx - 0.58 * dy
                if light > 0.36:
                    c = yl[5]
                elif light > 0.05:
                    c = yl[4]
                elif light > -0.28:
                    c = yl[3]
                else:
                    c = yl[2]
                put_px(img, x, y, c)
        # Crisp specular shine dot on each lemon + green stem calyx pixel at top
        hx = int(round(lcx - 0.8))
        hy = int(round(lcy - 0.8))
        put_px(img, hx, hy, yl[5])
        put_px(img, int(round(lcx - tip_dx * 1.2)), int(round(lcy - lry)), fl[4])

    return img


def draw_cork_vest_rack():
    # id "fa-harbor-cork-vest-rack": 32x32 px.
    # Three thick white dinner plates stand edgewise in a low navy cradle,
    # their graduated semicircles held behind a single brass rail across the front.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Contact shadow under low navy cradle (y=27..30)
    sh1 = P["asphalt"][0]
    sh2 = P["asphalt"][1]
    fill_ellipse(img, 16.0, 28.5, 13.8, 2.2, sh2)
    fill_ellipse(img, 16.0, 28.2, 12.0, 1.6, sh1)

    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    br = P["yellow"]

    # Back structural rim of the low navy cradle (y=17..22, x=4..27)
    d.rectangle([4, 17, 27, 23], fill=nv[0])
    d.rectangle([5, 18, 26, 19], fill=nv[3])
    d.rectangle([5, 20, 26, 22], fill=nv[1])

    # Three thick white dinner plates standing edgewise, nested front-to-back in 3/4 view!
    # Graduated semicircles: back plate sits higher/further back (slightly narrower perspective width or graduated sizes),
    # middle plate in middle slot, front plate closest and widest/lowest, so all three thick semicircular rims
    # and recessed plate wells read clearly!
    # Let's draw back-to-front so overlapping depth and thick porcelain edges read cleanly at 1x.
    # Plate specs: (cx, cy_base, rx, ry, thickness_top)
    # Note: standing edgewise facing forward (parallel to front rail), each plate shows:
    # - A thick top semicircular rim band (3px thick edge in 3/4 view so the thickness of the dinner plate is super clear!)
    # - The vertical/angled front porcelain face with a recessed circular inner well ring!
    plates = [
        # Back plate (largest / tallest arch at rear, or graduated smaller->larger; "graduated semicircles"
        # works great when radii step cleanly AND y offsets step in 3/4 perspective:
        # Back plate: widest/tallest arch rising highest at rear (rx=11.0, ry=10.5, cy=15.5) -> top at y=3!
        # Middle plate: medium arch in middle slot (rx=9.6, ry=9.2, cy=18.0) -> top at y=7!
        # Front plate: smaller arch in front slot (rx=8.2, ry=7.8, cy=20.5) -> top at y=11!
        # Wait: let's check both ways! Having largest in back (rx=11.2, top y=3), medium in middle (rx=9.6, top y=7),
        # smallest in front (rx=8.0, top y=11) means NOTHING gets hidden behind a bigger front plate —
        # ALL THREE graduated semicircles AND the front plate's full porcelain face + inner plate rim are 100% visible!
        (16.0, 16.0, 11.2, 11.2, 2),  # Back large dinner plate (top reaches y=3)
        (16.0, 18.5, 9.6, 9.4, 2),    # Middle medium dinner plate (top reaches y=7)
        (16.0, 21.0, 8.0, 7.6, 2),    # Front smaller dinner plate (top reaches y=11)
    ]

    for idx, (pcx, pcy, prx, pry, thick) in enumerate(plates):
        # Cast shadow onto previous plate right behind this one
        if idx > 0:
            for y in range(int(pcy - pry - thick - 1), int(pcy + 2)):
                for x in range(int(pcx - prx - 1), int(pcx + prx + 2)):
                    dx = (x - pcx) / (prx + 1.0)
                    dy = (y - (pcy - 1.2)) / (pry + 1.2)
                    if dy <= 0.15 and dx * dx + dy * dy <= 1.0:
                        r0, g0, b0, a0 = img.getpixel((x, y))
                        if a0 == 255 and (r0, g0, b0) in {c[:3] for c in wh + cw}:
                            put_px(img, x, y, cw[1])

        # 1) Thick top edge of the standing plate (shifted up by `thick` pixels to give 3/4 depth thickness!)
        # Collect union of shifted top arc and front semicircle face
        plate_pixels = {}  # (x, y) -> 'edge' or 'face'
        for y in range(1, int(pcy + 3)):
            for x in range(2, 30):
                # Front face semicircle: y <= pcy + 1 and inside (pcx, pcy, prx, pry)
                dx_f = (x - pcx) / prx
                dy_f = (y - pcy) / pry
                in_face = (y <= pcy + 1) and (dx_f * dx_f + dy_f * dy_f <= 1.0)

                # Thick back/top edge semicircle: shifted up by `thick` px (and -0.3 px left for 3/4 angle)
                in_thick = False
                for ty_off in range(1, thick + 1):
                    dx_t = (x - (pcx - 0.2)) / prx
                    dy_t = (y - (pcy - ty_off)) / pry
                    if y <= pcy and (dx_t * dx_t + dy_t * dy_t <= 1.0):
                        in_thick = True
                        break

                if in_face:
                    plate_pixels[(x, y)] = "face"
                elif in_thick:
                    plate_pixels[(x, y)] = "thick"

        # Draw plate silhouette with crisp ceramic outline (white[0] / coolwhite[0])
        for (x, y), kind in plate_pixels.items():
            is_outer = any(
                (x + ox, y + oy) not in plate_pixels
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
            )
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry

            if is_outer:
                # Dark porcelain outline (white[0] or coolwhite[0], slightly lighter on upper-left gleam)
                if dx < -0.25 and dy < -0.35:
                    put_px(img, x, y, wh[1])
                else:
                    put_px(img, x, y, wh[0])
            elif kind == "thick":
                # 3/4 top edge thickness of the thick white dinner plate! Brightest top-left porcelain highlight
                if dx < -0.15:
                    put_px(img, x, y, wh[6])
                elif dx < 0.35:
                    put_px(img, x, y, wh[5])
                else:
                    put_px(img, x, y, wh[3])
            else:
                # Front face of standing dinner plate
                dist_f = math.sqrt(dx * dx + dy * dy)
                # Border between thick top bevel and front face
                is_top_bevel = ((x, y - 1) in plate_pixels and plate_pixels[(x, y - 1)] == "thick")
                if is_top_bevel:
                    # Crisp rim crease separating top thickness from front face
                    put_px(img, x, y, wh[2] if dx < 0.2 else wh[1])
                elif 0.58 <= dist_f <= 0.68:
                    # Classic dinner plate inner rim ridge / recessed well border!
                    # Top-left inner step catches shadow, bottom-right catches rim light
                    put_px(img, x, y, wh[2] if dx < 0.1 else wh[3])
                elif dist_f < 0.58:
                    # Recessed inner eating well of plate
                    light = -0.45 * dx - 0.35 * dy
                    if light > 0.12:
                        put_px(img, x, y, wh[5])
                    elif light > -0.15:
                        put_px(img, x, y, wh[4])
                    else:
                        put_px(img, x, y, wh[3])
                else:
                    # Outer flat flange of dinner plate face
                    light = -0.55 * dx - 0.45 * dy
                    if light > 0.22:
                        put_px(img, x, y, wh[6])
                    elif light > -0.08:
                        put_px(img, x, y, wh[5])
                    elif light > -0.32:
                        put_px(img, x, y, wh[4])
                    else:
                        put_px(img, x, y, wh[3])

    # Low navy cradle side cheeks, slotted top ledges, and front base wall (3/4 view)
    # Left & right thick navy cradle side walls rising gently to hold the plates + support the brass rail
    # Left cheek: x=3..6, y=17..27; Right cheek: x=25..28, y=17..27
    for side_x0, is_left in [(3, True), (25, False)]:
        # Sloped/stepped cradle cheek profile: higher at front post (y=17) & rear post (y=17)
        for y in range(17, 28):
            for x in range(side_x0, side_x0 + 4):
                is_border = (
                    x == side_x0
                    or x == side_x0 + 3
                    or y == 17
                    or y == 27
                )
                if is_border:
                    put_px(img, x, y, nv[0])
                elif y == 18:
                    # Top plane of side cheek wall
                    put_px(img, x, y, nv[5] if is_left else nv[4])
                else:
                    # Front/side shaded navy wood/painted metal
                    if is_left:
                        put_px(img, x, y, nv[3] if x == side_x0 + 1 else nv[2])
                    else:
                        put_px(img, x, y, nv[2] if x == side_x0 + 1 else nv[1])

    # Visible inner slot dividers on top plane of cradle cheeks (3/4 detail showing the 3 plate slots!)
    for sy in (18, 20):
        put_px(img, 6, sy, nv[0])
        put_px(img, 25, sy, nv[0])

    # Low navy cradle front apron / base beam across the bottom front (x=3..28, y=22..28)
    # Curved dip in the top center of the low cradle apron (y=23 in center, y=22 near sides) so plates sit visibly nested inside!
    for x in range(3, 29):
        top_y = 23 if (9 <= x <= 22) else 22
        for y in range(top_y, 29):
            if x in (3, 28) or y == 28 or y == top_y:
                put_px(img, x, y, nv[0])
            elif y == top_y + 1:
                # Top ledge bevel of low navy cradle front wall
                put_px(img, x, y, nv[5] if x < 14 else (nv[4] if x < 23 else nv[3]))
            elif y == top_y + 2:
                put_px(img, x, y, nv[3] if x < 18 else nv[2])
            elif y == top_y + 3:
                put_px(img, x, y, nv[2] if x < 16 else nv[1])
            else:
                put_px(img, x, y, nv[1])

    # Small recessed cutout feet under front corners of navy cradle (x=9..22 at y=28 open/shadowed)
    for x in range(9, 23):
        put_px(img, x, 27, nv[0])
        put_px(img, x, 28, sh1)
    # Corner joinery / brass pins on navy cradle front
    put_px(img, 5, 25, nv[4])
    put_px(img, 26, 25, nv[3])

    # Single gleaming brass retaining rail across the front (holding the graduated plates behind it!)
    # Positioned at y=18..20 spanning from left cradle post (x=5) to right cradle post (x=26)
    # First cast a subtle 1px drop shadow from the brass rail onto the front white plate at y=21
    for x in range(8, 24):
        r0, g0, b0, a0 = img.getpixel((x, 21))
        if a0 == 255 and (r0, g0, b0) in {c[:3] for c in wh + cw}:
            put_px(img, x, 21, cw[2])

    # Draw brass rail mounting brackets on left & right cradle posts (x=4..6 and x=25..27, y=17..20)
    for bx0, is_left in [(4, True), (25, False)]:
        d.rectangle([bx0, 17, bx0 + 2, 20], fill=br[0])
        put_px(img, bx0 + 1, 18, br[5] if is_left else br[4])
        put_px(img, bx0 + 1, 19, br[3] if is_left else br[2])

    # Single horizontal cylindrical brass bar across the front (x=6..25, y=18..20)
    # 3px tall (top dark outline y=17/18? Wait: 3px total or 4px total:
    # Let's make y=17 top outline br[0]/br[1], y=18 bright brass gleam br[5]/br[4], y=19 warm gold core br[3]/br[2], y=20 dark bottom outline br[0])
    # Checking coverage: front plate top is at y=11, cradle base is at y=23, so a 4px rail (y=17..20) leaves
    # y=11..16 (6 rows of front plate arch above rail) AND y=21..22 (white plate belly visible BELOW the rail above the navy cradle!)
    # Seeing the white plate both ABOVE and BELOW the single brass rail makes it 1000% unmistakable as a rail holding plates!
    for x in range(6, 26):
        # Top dark brass outline
        put_px(img, x, 17, br[1] if 8 <= x <= 16 else br[0])
        # Top cylindrical specular highlight
        if 8 <= x <= 14:
            put_px(img, x, 18, br[5])
        elif x <= 21:
            put_px(img, x, 18, br[4])
        else:
            put_px(img, x, 18, br[3])
        # Lower cylindrical brass body
        if x <= 13:
            put_px(img, x, 19, br[3])
        elif x <= 21:
            put_px(img, x, 19, br[2])
        else:
            put_px(img, x, 19, br[1])
        # Bottom dark brass outline
        put_px(img, x, 20, br[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-copper-bathtub-cargo": (draw_copper_bathtub_cargo(), (48, 32)),
        "fa-harbor-citrus-sapling-cargo": (draw_citrus_sapling_cargo(), (32, 48)),
        "fa-harbor-cork-vest-rack": (draw_cork_vest_rack(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()