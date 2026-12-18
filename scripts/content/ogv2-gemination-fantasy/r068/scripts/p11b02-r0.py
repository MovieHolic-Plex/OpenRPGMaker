import os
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


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_sleigh_bellows():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    st = RAMPS["steel"]
    cw = RAMPS["coolwhite"]
    wh = RAMPS["white"]
    gr = RAMPS["green"]
    yl = RAMPS["yellow"]
    wd = RAMPS["wood"]
    pv = RAMPS["pavement"]

    # Upper silver leaf top-plane vertical bounds: x -> (y_top, y_bot)
    # Hinged on the left (x=8..9) and tilted open toward the broad cordate leaf base on the right (x=28..29)
    upper_top = {
        8: (14, 16),
        9: (13, 16),
        10: (11, 15),
        11: (10, 15),
        12: (9, 15),
        13: (8, 15),
        14: (8, 14),   # leaf lobe scallop waist 1
        15: (6, 15),
        16: (5, 15),
        17: (5, 15),
        18: (4, 15),
        19: (4, 15),
        20: (4, 14),
        21: (5, 13),   # leaf lobe scallop waist 2
        22: (4, 14),
        23: (3, 13),
        24: (3, 13),
        25: (3, 12),
        26: (4, 12),
        27: (4, 11),
    }

    # Lower silver leaf board resting flat on the floor: x -> y_bottom_outline
    lower_bot = {
        9: 20,
        10: 22,
        11: 23,
        12: 24,
        13: 25,
        14: 24,   # matching scallop waist 1
        15: 26,
        16: 27,
        17: 28,
        18: 28,
        19: 28,
        20: 28,
        21: 27,   # matching scallop waist 2
        22: 28,
        23: 27,
        24: 27,
        25: 26,
        26: 26,
        27: 25,
        28: 24,
        29: 23,
        30: 21,
    }

    # 1. Soft opaque contact shadow under the resting bottom board and hinge base
    px(img, 7, 21, pv[1])
    px(img, 8, 21, pv[0])
    px(img, 9, 21, pv[0])
    for x, yb in lower_bot.items():
        if 10 <= x <= 29:
            shade = pv[0] if 13 <= x <= 27 else pv[1]
            px(img, x, yb + 1, shade)
            if 17 <= x <= 22:
                px(img, x, yb + 2, pv[1])

    # 2. Lower silver leaf-shaped board (protruding top silver shelf + sculpted front edge + dark steel outline)
    for x, yb in lower_bot.items():
        if x == 9:
            px(img, x, 19, st[3])
            px(img, x, 20, st[0])
        elif x == 30:
            # Pointed right leaf lobe tip of bottom board
            px(img, x, 20, st[1])
            px(img, x, 21, st[0])
        elif x == 29:
            px(img, x, 20, st[1])
            px(img, x, 21, st[5])
            px(img, x, 22, st[3])
            px(img, x, 23, st[0])
        else:
            shelf_y = yb - 2
            bevel_y = yb - 1
            if 12 <= x <= 19:
                shelf_col = cw[3]
            elif x <= 11 or x <= 24:
                shelf_col = st[5]
            else:
                shelf_col = st[4]
            bevel_col = st[3] if x <= 20 else st[2]
            px(img, x, shelf_y, shelf_col)
            px(img, x, bevel_y, bevel_col)
            px(img, x, yb, st[0])
            # Extra inner fill so no gap appears under the green leather
            px(img, x, shelf_y - 1, st[2])

    # 3. Pleated green leather bellows chamber between upper and lower silver leaf boards
    for x in range(10, 29):
        if x <= 27:
            _, ut_bot = upper_top[x]
            upper_rim_bot = ut_bot + (1 if x <= 9 else 2)
        else:
            # x == 28 under lower-right leaf lobe (y=8..10 -> front rim at 11..12)
            upper_rim_bot = 12

        y_l1 = upper_rim_bot + 1
        y_l2 = lower_bot[x] - 3
        h = y_l2 - y_l1 + 1
        if h <= 0:
            continue

        # Left vertical boundary outline of leather near hinge
        for dy in range(h):
            y = y_l1 + dy
            # Map column height smoothly onto 9-row 3-pleat accordion profile
            idx = (dy * 9) // h if h < 9 else min(8, dy)
            is_bright_zone = 12 <= x <= 21
            is_mid_zone = 22 <= x <= 25

            if idx == 0:
                col = gr[0] if x >= 24 else gr[1]
            elif idx == 1:
                col = gr[5] if (15 <= x <= 19) else (gr[4] if is_bright_zone else (gr[3] if is_mid_zone else gr[2]))
            elif idx == 2:
                col = gr[3] if is_bright_zone else gr[2]
            elif idx == 3:
                col = gr[0]
            elif idx == 4:
                col = gr[5] if (15 <= x <= 20) else (gr[4] if is_bright_zone else (gr[3] if is_mid_zone else gr[2]))
            elif idx == 5:
                col = gr[3] if is_bright_zone else (gr[2] if is_mid_zone else gr[1])
            elif idx == 6:
                col = gr[0]
            elif idx == 7:
                col = gr[4] if is_bright_zone else (gr[3] if is_mid_zone else gr[2])
            else:
                col = gr[1] if x <= 21 else gr[0]

            if x == 10:
                col = gr[1] if dy == 0 else gr[0]
            px(img, x, y, col)

    # Crisp sawtooth accordion zig-zag profile on the wide-open right side (x=27..29, y=13..21)
    # Clear valley notches at x=28..29 so the 3 outward bellows teeth read unmistakably
    img.putpixel((28, 16), (0, 0, 0, 0))
    img.putpixel((28, 19), (0, 0, 0, 0))
    px(img, 28, 13, gr[0])
    # Tooth 1 (y=14..15)
    px(img, 28, 14, gr[2])
    px(img, 29, 14, gr[0])
    px(img, 28, 15, gr[0])
    # Valley 1 (y=16)
    px(img, 27, 16, gr[0])
    # Tooth 2 (y=17..18)
    px(img, 28, 17, gr[2])
    px(img, 29, 17, gr[0])
    px(img, 28, 18, gr[0])
    # Valley 2 (y=19)
    px(img, 27, 19, gr[0])
    # Tooth 3 (y=20..21)
    px(img, 28, 20, gr[2])
    px(img, 29, 20, gr[0])
    px(img, 28, 21, gr[0])

    # 4. Upper silver leaf-shaped board (top plane + cordate right lobes + sculpted front rim)
    for x, (yt, yb) in upper_top.items():
        for y in range(yt, yb + 1):
            if y == yt:
                # Top-left lit outline uses steel[1], right shaded outline uses steel[0]
                col = st[1] if x <= 24 else st[0]
            elif y == yt + 1 and 11 <= x <= 23:
                # Crisp top-left specular silver catchlight
                col = wh[6] if 15 <= x <= 20 else cw[5]
            elif y == yb:
                # Front corner bevel catchlight separating top surface from vertical rim
                col = cw[5] if 13 <= x <= 20 else (cw[3] if x <= 24 else st[5])
            else:
                # Smooth top-left to bottom-right metallic silver shading across the broad leaf
                diag = (x - 10) + (y - 5) * 1.3
                if diag < 9:
                    col = cw[5]
                elif diag < 14:
                    col = cw[4]
                elif diag < 19:
                    col = cw[3]
                elif diag < 23:
                    col = st[5]
                else:
                    col = st[4]
            px(img, x, y, col)

        # Front vertical thickness of upper silver leaf board
        if x == 9:
            px(img, x, yb + 1, st[0])
        elif x >= 10:
            bevel_col = st[4] if x <= 19 else (st[3] if x <= 24 else st[2])
            px(img, x, yb + 1, bevel_col)
            px(img, x, yb + 2, st[0])

    # Cordate twin leaf lobes & heart cleft on the right end of the upper board (x=28..29)
    # Upper right lobe
    px(img, 28, 4, st[0])
    px(img, 28, 5, st[5])
    px(img, 28, 6, st[0])
    px(img, 29, 5, st[1])
    px(img, 29, 6, st[0])
    # Cleft notch vertex at (27, 7)
    px(img, 27, 7, st[0])
    # Lower right lobe + front thickness
    px(img, 28, 8, st[1])
    px(img, 28, 9, st[4])
    px(img, 28, 10, st[5])
    px(img, 28, 11, st[2])
    px(img, 28, 12, st[0])
    px(img, 29, 9, st[0])
    px(img, 29, 10, st[3])
    px(img, 29, 11, st[0])

    # Small brass tacks along the front edge of the upper silver board
    for tx in (13, 18, 24):
        _, yb = upper_top[tx]
        px(img, tx, yb + 1, yl[4])

    # 5. Engraved elven leaf midrib and lateral veins on the silver top surface
    midrib = [
        (9, 14), (10, 13), (11, 13), (12, 12), (13, 12),
        (14, 11), (15, 11), (16, 10), (17, 10),
        (25, 8), (26, 7),
    ]
    for vx, vy in midrib:
        px(img, vx, vy, st[3])
        if vy - 1 > upper_top.get(vx, (0, 0))[0]:
            px(img, vx, vy - 1, wh[6] if vx <= 17 else cw[4])

    # Feathered lateral leaf veins branching toward the scalloped lobes
    upper_veins = [(12, 11), (13, 10), (15, 9), (16, 8), (17, 7)]
    lower_veins = [(12, 13), (13, 14), (15, 12), (16, 13)]
    for vx, vy in upper_veins:
        px(img, vx, vy, cw[1])
    for vx, vy in lower_veins:
        px(img, vx, vy, st[3])

    # 6. Raised foot pedal on top of the upper silver board (x=18..24)
    # Subtle contact shadow cast by the raised pedal onto the silver surface
    for sx, sy in [(18, 12), (19, 12), (20, 12), (22, 11), (23, 11), (24, 10)]:
        px(img, sx, sy, st[3])

    # Dark saddle-leather ribbed pedal pad (tilted parallel to the upper leaf board)
    # x=18 (rounded heel)
    px(img, 18, 8, wd[1])
    px(img, 18, 9, wd[5])
    px(img, 18, 10, wd[3])
    px(img, 18, 11, wd[0])
    # x=19 (tread groove + pad)
    px(img, 19, 7, wd[1])
    px(img, 19, 8, wd[5])
    px(img, 19, 9, wd[2])
    px(img, 19, 10, wd[4])
    px(img, 19, 11, wd[0])
    # x=22 (right of brass foot-strap, shaded tuck next to strap arch)
    px(img, 22, 6, wd[1])
    px(img, 22, 7, wd[3])
    px(img, 22, 8, wd[1])
    px(img, 22, 9, wd[3])
    px(img, 22, 10, wd[0])
    # x=23 (lit tread ridge)
    px(img, 23, 6, wd[1])
    px(img, 23, 7, wd[5])
    px(img, 23, 8, wd[4])
    px(img, 23, 9, wd[2])
    px(img, 23, 10, wd[0])
    # x=24 (rounded toe of pedal)
    px(img, 24, 6, wd[1])
    px(img, 24, 7, wd[4])
    px(img, 24, 8, wd[3])
    px(img, 24, 9, wd[0])

    # Gleaming brass stirrup / toe-strap arching over the foot pedal (x=20..21)
    px(img, 20, 6, yl[1])
    px(img, 20, 7, yl[5])
    px(img, 20, 8, yl[4])
    px(img, 20, 9, yl[4])
    px(img, 20, 10, yl[2])
    px(img, 20, 11, yl[0])

    px(img, 21, 6, yl[1])
    px(img, 21, 7, yl[4])
    px(img, 21, 8, yl[3])
    px(img, 21, 9, yl[2])
    px(img, 21, 10, yl[0])

    # 7. Short brass nozzle and hinged brass bolster collar on the left (x=1..9)
    # Curved brass bolster lip clamping the tips of both silver leaf boards (x=9)
    px(img, 9, 14, yl[0])
    px(img, 9, 15, yl[4])
    px(img, 9, 16, yl[3])
    px(img, 9, 17, yl[2])
    px(img, 9, 18, yl[1])
    px(img, 9, 19, yl[0])

    # Brass hinge bolster block with gleaming hinge pin rivet (x=7..8, y=13..20)
    px(img, 7, 13, yl[1])
    px(img, 8, 13, yl[0])
    px(img, 7, 14, yl[5])
    px(img, 8, 14, yl[4])
    px(img, 7, 15, yl[4])
    px(img, 8, 15, yl[3])
    px(img, 7, 16, yl[3])
    px(img, 8, 16, yl[5])  # hinge pin highlight
    px(img, 7, 17, yl[2])
    px(img, 8, 17, yl[1])  # hinge pin shadow
    px(img, 7, 18, yl[2])
    px(img, 8, 18, yl[2])
    px(img, 7, 19, yl[1])
    px(img, 8, 19, yl[1])
    px(img, 7, 20, yl[0])
    px(img, 8, 20, yl[0])

    # Stepped brass ferrule ring (x=5..6, y=14..19)
    for x in (5, 6):
        px(img, x, 14, yl[1])
        px(img, x, 15, yl[5] if x == 5 else yl[4])
        px(img, x, 16, yl[4] if x == 5 else yl[3])
        px(img, x, 17, yl[3] if x == 5 else yl[2])
        px(img, x, 18, yl[1])
        px(img, x, 19, yl[0])

    # Short tapered brass nozzle spout (x=2..4, y=15..18)
    for x in (2, 3, 4):
        px(img, x, 15, yl[1])
        px(img, x, 16, yl[5] if x == 2 else yl[4])
        px(img, x, 17, yl[3] if x <= 3 else yl[2])
        px(img, x, 18, yl[0])

    # Brass nozzle mouth & dark bore opening (x=1, y=15..17)
    px(img, 1, 15, yl[1])
    px(img, 1, 16, yl[0])
    px(img, 1, 17, yl[0])

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-elf-silver-leaf-sleigh-bellows"
    img = draw_sleigh_bellows()
    validate_sprite(img, (32, 32))
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()