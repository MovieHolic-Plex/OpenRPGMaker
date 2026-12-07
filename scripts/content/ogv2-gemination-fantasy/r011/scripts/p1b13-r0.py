import os
import sys
from PIL import Image

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp_colors in PALETTE.values():
    for c in ramp_colors:
        ALLOWED_RGB.add(hex_to_rgba(c)[:3])


def get_color(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def validate_image(img):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_forge_blower():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def p(x, y, color):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = color

    def rect(x0, y0, x1, y1, color):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                p(x, y, color)

    # Ramps:
    # tile: blue iron housing (0..6)
    # steel: iron base, bolts, collar, dark interior (0..6)
    # yellow: brass crank and axle hub (0..5)
    # wood: crank wooden handle grip (0..6)
    # asphalt: opaque contact shadow on floor (0..2)

    T = [get_color("tile", i) for i in range(7)]
    S = [get_color("steel", i) for i in range(7)]
    Y = [get_color("yellow", i) for i in range(6)]
    W = [get_color("wood", i) for i in range(7)]
    A = [get_color("asphalt", i) for i in range(6)]

    # 1. Soft contact shadow at base (3/4 top-down ground footprint)
    for y in range(26, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.5
            dy = (y - 28.0) / 2.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d < 0.55:
                    p(x, y, A[0])
                elif d < 0.85:
                    p(x, y, A[1])
                else:
                    p(x, y, A[2])

    # 2. Two splayed iron feet (left foot x=5..11, right foot x=19..25, y=23..29)
    # Left foot
    rect(6, 23, 11, 25, S[2])
    rect(5, 25, 10, 28, S[3])
    # Top plane of left foot (visible 3/4 top face)
    rect(6, 25, 9, 26, S[4])
    p(6, 25, S[5])
    # Front face of left foot
    rect(6, 27, 9, 28, S[2])
    # Outline left foot with steel[0]
    for x in range(5, 11):
        p(x, 29, S[0])
    for y in range(25, 29):
        p(4, y, S[0])
        p(10, y, S[0])
    p(5, 24, S[0])
    p(6, 23, S[0])
    # Floor bolt on left foot
    p(7, 26, S[6])
    p(8, 26, S[1])

    # Right foot (splayed outward to the right)
    rect(19, 23, 24, 25, S[1])
    rect(20, 25, 25, 28, S[2])
    # Top plane of right foot
    rect(21, 25, 24, 26, S[3])
    p(21, 25, S[4])
    # Front face of right foot
    rect(21, 27, 24, 28, S[1])
    # Outline right foot with steel[0]
    for x in range(20, 26):
        p(x, 29, S[0])
    for y in range(25, 29):
        p(20, y, S[0])
        p(26, y, S[0])
    p(25, 24, S[0])
    p(24, 23, S[0])
    # Floor bolt on right foot
    p(23, 26, S[5])
    p(23, 27, S[0])

    # Connecting iron brace between feet under the snail drum
    rect(11, 25, 19, 26, S[1])
    rect(11, 27, 19, 27, S[0])

    # 3. Snail-shaped blue iron fan housing (3/4 top-down cylinder/scroll)
    # In 3/4 view, the housing has a thick rounded top plane (the upper rim of the scroll drum,
    # y=7..14) and a round front plate + scroll casing front face (y=11..25), plus a tangential
    # scroll neck sweeping up on the right side (x=19..26, y=5..17) into the crown square outlet.

    cx, cy = 14.5, 16.5
    # Back/Top 3D depth extrude of the snail drum (shifted up-left by 4px to show 3/4 top plane)
    # Plus right-hand scroll volute swelling out to x=26 and rising to y=5
    drum_mask = set()
    for y in range(6, 26):
        for x in range(5, 26):
            # Front circle centered at (14.5, 17.5), radius 8.5
            d_front = ((x - 14.5) / 8.8) ** 2 + ((y - 17.5) / 8.2) ** 2
            # Top/back rim circle centered at (14.5, 13.5), radius 8.5 (creates 3/4 top plane)
            d_top = ((x - 14.5) / 8.8) ** 2 + ((y - 13.5) / 7.5) ** 2
            # Cylinder bridge between top and front
            in_bridge = (6 <= x <= 23) and (13 <= y <= 18) and (abs(x - 14.5) <= 8.6)
            # Snail volute expansion on the right side sweeping up into the crown outlet (x=17..25, y=6..18)
            in_volute = (17 <= x <= 25) and (6 <= y <= 18) and ((x - 17) * 0.4 + (6 - y) <= 2.5)
            if d_front <= 1.0 or d_top <= 1.0 or in_bridge or in_volute:
                drum_mask.add((x, y))

    # Draw outer silhouette and 3/4 top plane + front volume of the blue iron snail housing
    for x, y in drum_mask:
        # Check if edge pixel
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in drum_mask:
                is_edge = True
                break
        if is_edge:
            p(x, y, T[0])
        else:
            # Determine if pixel belongs to the 3/4 TOP PLANE of the drum/scroll or the FRONT FACE
            # The front face is the circle centered at (14.5, 18.0) plus the front of the right volute
            d_front_face = ((x - 14.5) / 7.8) ** 2 + ((y - 18.2) / 7.0) ** 2
            in_volute_front = (18 <= x <= 24) and (10 <= y <= 18)

            if d_front_face > 1.0 and not in_volute_front and y < 17:
                # 3/4 Top Plane of the snail drum (clearly visible ~35% of body height)
                # Lit from top-left
                if x < 12 and y < 11:
                    p(x, y, T[5])
                elif x < 16 and y < 12:
                    p(x, y, T[4])
                elif x < 20:
                    p(x, y, T[3])
                else:
                    p(x, y, T[2])
            else:
                # Front face of the snail scroll housing
                if x < 11 and y < 16:
                    p(x, y, T[3])
                elif x > 20 or y > 22:
                    p(x, y, T[1])
                else:
                    p(x, y, T[2])

    # Add specular rim highlight along the boundary between the 3/4 top plane and front face
    for x in range(7, 24):
        # Curved front rim line across y=10..12
        ry = int(round(11.2 - 2.2 * (1.0 - ((x - 14.5) / 8.5) ** 2)))
        if (x, ry) in drum_mask:
            p(x, ry, T[5] if x < 17 else T[4])
            if x < 14 and (x, ry - 1) in drum_mask:
                p(x, ry - 1, T[6])

    # Ribbed seam lines on the 3/4 top plane of the scroll casing to show cast-iron segments
    for y in range(7, 11):
        p(11, y, T[3])
        p(12, y, T[5])
        p(16, y, T[2])
        p(17, y, T[4])

    # 4. Short square outlet at the crown (x=17..26, y=2..9) in 3/4 top-down view
    # Shows a heavy square flange collar at the base (y=8..9), short square neck (y=5..8),
    # and clearly visible 3/4 square top opening (y=2..5) with dark interior bore.
    # Collar flange around base of square outlet:
    rect(16, 8, 26, 9, S[0])
    rect(17, 8, 25, 8, S[3])
    p(17, 8, S[5])
    p(18, 8, S[4])
    p(25, 8, S[1])

    # Square outlet body (x=17..25, y=2..7)
    rect(17, 2, 25, 7, T[0])
    # Front face of square outlet (y=5..7)
    rect(18, 5, 22, 7, T[3])
    rect(18, 5, 19, 7, T[4])
    # Right side face of square outlet (x=23..24, y=4..7) shaded darker
    rect(23, 4, 24, 7, T[1])
    p(22, 5, T[5])  # Front-right vertical corner edge highlight

    # Top plane of the square outlet (x=17..25, y=2..5)
    rect(18, 3, 24, 4, T[5])
    p(18, 3, T[6])
    p(19, 3, T[6])
    p(24, 4, T[3])
    # Front lip highlight of square crown opening
    for x in range(18, 24):
        p(x, 5, T[5] if x < 22 else T[4])

    # Square interior exhaust opening inside the top plane
    rect(19, 3, 23, 4, T[0])
    rect(20, 3, 22, 4, S[0])
    p(23, 4, T[2])  # Inner right wall catching light

    # 5. Round front plate bolted onto the snail housing (centered at x=14.5, y=18.0, radius 6.2)
    for y in range(11, 25):
        for x in range(8, 22):
            dist = ((x - 14.5) / 6.2) ** 2 + ((y - 18.0) / 6.0) ** 2
            if dist <= 1.0:
                if dist >= 0.76:
                    # Beveled rim of the round front plate
                    if x < 14 and y < 18:
                        p(x, y, T[5])
                    elif x > 15 and y > 18:
                        p(x, y, T[0])
                    else:
                        p(x, y, T[1])
                elif dist >= 0.58:
                    # Recessed channel inside the plate rim
                    p(x, y, T[1] if (x < 15 and y < 18) else T[2])
                else:
                    # Inner domed disk of the round front plate
                    if x < 14 and y < 17:
                        p(x, y, T[4])
                    elif x < 16 and y < 19:
                        p(x, y, T[3])
                    else:
                        p(x, y, T[2])

    # Steel rivets/bolts spaced around the perimeter of the round front plate
    rivets = [(14, 12), (10, 14), (19, 14), (9, 18), (20, 18), (11, 22), (18, 22)]
    for rx, ry in rivets:
        p(rx, ry, S[5])
        p(rx + 1, ry, S[1])

    # 6. Brass crank crossing its round front plate
    # Central brass gear hub / boss at (14..15, 17..18)
    rect(13, 16, 16, 19, Y[0])
    rect(13, 16, 15, 18, Y[3])
    p(13, 16, Y[5])
    p(14, 16, Y[4])
    p(13, 17, Y[4])
    p(15, 18, Y[2])

    # Brass crank arm crossing diagonally across the round front plate
    # Runs from top-left counter-balance (x=10, y=14) through the center hub (14.5, 17.5)
    # down-right across the plate to the wooden handle at (x=21..25, y=21..22)
    crank_arm_pixels = [
        # Upper-left counterweight lobe on the front plate
        (10, 14, Y[0]),
        (11, 14, Y[0]),
        (12, 14, Y[0]),
        (10, 15, Y[0]),
        (11, 15, Y[5]),
        (12, 15, Y[4]),
        (13, 15, Y[0]),
        (10, 16, Y[0]),
        (11, 16, Y[3]),
        (12, 16, Y[2]),
        (11, 17, Y[0]),
        (12, 17, Y[0]),
        # Center shaft cap highlight
        (14, 17, Y[5]),
        (15, 17, Y[3]),
        (14, 18, Y[3]),
        (15, 18, Y[1]),
        # Lower-right crank bar crossing the front plate
        (16, 17, Y[0]),
        (17, 17, Y[0]),
        (16, 18, Y[4]),
        (17, 18, Y[4]),
        (18, 18, Y[0]),
        (19, 18, Y[0]),
        (15, 19, Y[0]),
        (16, 19, Y[2]),
        (17, 19, Y[3]),
        (18, 19, Y[4]),
        (19, 19, Y[3]),
        (20, 19, Y[0]),
        (16, 20, Y[0]),
        (17, 20, Y[0]),
        (18, 20, Y[2]),
        (19, 20, Y[3]),
        (20, 20, Y[4]),
        (21, 20, Y[0]),
        (18, 21, Y[0]),
        (19, 21, Y[0]),
        (20, 21, Y[2]),
        (21, 21, Y[3]),
        (20, 22, Y[0]),
        (21, 22, Y[0]),
    ]
    for cx_p, cy_p, col in crank_arm_pixels:
        p(cx_p, cy_p, col)

    # Wood-and-brass crank handle projecting forward/right at (x=21..26, y=19..22)
    # Outlined in wood[0], with warm wood shading and a brass end-pin
    rect(21, 19, 26, 22, W[0])
    rect(22, 20, 25, 20, W[5])
    p(22, 20, W[6])
    rect(22, 21, 25, 21, W[3])
    p(25, 21, W[2])
    # Brass ferrule/nut at tip of wooden handle
    p(26, 20, Y[4])
    p(26, 21, Y[1])
    p(27, 20, Y[0])
    p(27, 21, Y[0])

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_forge_blower()
    validate_image(sprite)
    out_path = os.path.join(out_dir, "fa-forge-blower.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()