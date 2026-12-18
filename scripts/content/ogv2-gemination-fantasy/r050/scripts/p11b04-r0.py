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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def draw_thundercloud_bass_drum() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    def hline(x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            put(x, y, col)

    navy = PAL["navy"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]

    # 1. Opaque ground contact shadow under the wooden stand
    hline(5, 26, 29, asphalt[0])
    hline(6, 25, 30, asphalt[1])
    hline(6, 9, 30, asphalt[0])
    hline(22, 25, 30, asphalt[0])
    put(4, 28, asphalt[1])
    put(5, 28, asphalt[0])
    put(26, 28, asphalt[0])
    put(27, 28, asphalt[1])

    # 2. Rear wooden cradle stand structure (behind cylinder)
    # Left receding runner & rear post
    put(3, 24, wood[0])
    put(4, 23, wood[0])
    put(4, 24, cedar[3])
    put(4, 25, wood[3])
    put(4, 26, wood[0])
    put(5, 24, wood[0])
    put(5, 25, cedar[3])
    put(5, 26, wood[3])
    put(5, 27, wood[0])

    # Shaded interior rear stretcher under drum belly
    hline(10, 21, 24, wood[2])

    # Right receding runner & rear cradle post
    for y in range(19, 27):
        put(28, y, wood[0] if y >= 21 else (0, 0, 0, 0))
    put(26, 19, wood[0])
    put(27, 19, wood[0])
    put(26, 20, cedar[3])
    put(27, 20, wood[3])
    put(28, 20, wood[0])
    for y in range(21, 26):
        put(26, y, wood[3])
        put(27, y, wood[2])
        put(28, y, wood[0])
    put(25, 26, cedar[3])
    put(26, 26, wood[2])
    put(27, 26, wood[0])
    put(25, 27, wood[2])
    put(26, 27, wood[0])

    # 3. Swept 3/4 horizontal bass drum cylinder (front-left (7.5, 14.5) -> back-right (22.5, 13.5))
    rx_outer, ry_outer = 5.7, 9.85
    cyl_mask: set[tuple[int, int]] = set()
    for y in range(32):
        for x in range(32):
            for step in range(61):
                s = step / 60.0
                cx_s = 7.5 + 15.0 * s
                cy_s = 14.5 - 1.0 * s
                d = ((x - cx_s) / rx_outer) ** 2 + ((y - cy_s) / ry_outer) ** 2
                if d <= 1.0:
                    cyl_mask.add((x, y))
                    break

    x_right_by_y: dict[int, int] = {}
    for x, y in cyl_mask:
        if y not in x_right_by_y or x > x_right_by_y[y]:
            x_right_by_y[y] = x

    for x, y in sorted(cyl_mask):
        is_border = any(
            (x + dx, y + dy) not in cyl_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(x, y, navy[0])
            continue

        t_x = max(0.0, min(1.0, (x - 7.5) / 15.0))
        cy_local = 14.5 - 1.0 * t_x
        v = (y - cy_local) / ry_outer

        # Rear counterhoop band on the right end
        xr = x_right_by_y[y]
        in_rear_hoop = (x == xr - 1) or (x >= 21 and (y - 1, x) not in cyl_mask)
        if x == xr - 1:
            if v < -0.35:
                col = blue[3]
            elif v < 0.25:
                col = navy[3]
            else:
                col = navy[1]
            put(x, y, col)
            continue
        if x == xr - 2 and x >= 19:
            # Subtle step crease inside rear hoop
            if v < -0.35:
                put(x, y, blue[2])
            elif v < 0.25:
                put(x, y, navy[1])
            else:
                put(x, y, navy[0])
            continue

        # Cylindrical midnight-blue shell shading (top plane lit from top-left)
        if v < -0.76:
            col = blue[2]
        elif v < -0.50:
            if x <= 16 and -0.68 <= v <= -0.55:
                col = blue[5]
            elif x <= 21:
                col = blue[4]
            else:
                col = blue[3]
        elif v < -0.18:
            col = blue[3] if x <= 23 else blue[2]
        elif v < 0.18:
            col = blue[2] if x <= 23 else navy[2]
        elif v < 0.55:
            col = blue[1] if x <= 22 else navy[1]
        else:
            col = navy[1]

        put(x, y, col)

    # 4. Front-left counterhoop & pale hide drumhead
    front_mask: set[tuple[int, int]] = set()
    hide_mask: set[tuple[int, int]] = set()
    rx_hide, ry_hide = 3.9, 7.9

    for y in range(32):
        for x in range(32):
            df = ((x - 7.5) / rx_outer) ** 2 + ((y - 14.5) / ry_outer) ** 2
            if df <= 1.0:
                front_mask.add((x, y))
            dh = ((x - 7.5) / rx_hide) ** 2 + ((y - 14.5) / ry_hide) ** 2
            if dh <= 1.0:
                hide_mask.add((x, y))

    front_right_by_y: dict[int, int] = {}
    hide_left_by_y: dict[int, int] = {}
    for x, y in front_mask:
        if y not in front_right_by_y or x > front_right_by_y[y]:
            front_right_by_y[y] = x
    for x, y in hide_mask:
        if y not in hide_left_by_y or x < hide_left_by_y[y]:
            hide_left_by_y[y] = x

    # Step-down crease right behind the front counterhoop onto the shell
    for y, xf in front_right_by_y.items():
        if (xf + 1, y) in cyl_mask:
            if y <= 8:
                put(xf + 1, y, blue[1])
            elif y <= 14:
                put(xf + 1, y, navy[1])
            else:
                put(xf + 1, y, navy[0])

    # Draw front counterhoop
    for x, y in sorted(front_mask - hide_mask):
        is_outer = any(
            (x + dx, y + dy) not in front_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            if x > 8 and 7 <= y <= 14:
                put(x, y, navy[1])
            else:
                put(x, y, navy[0])
        else:
            if y <= 11 and x <= 9:
                put(x, y, blue[4] if (x <= 7 and y <= 9) else blue[3])
            elif y <= 15:
                put(x, y, blue[2] if x <= 6 else navy[3])
            elif y <= 20:
                put(x, y, navy[2])
            else:
                put(x, y, navy[1])

    # Draw taut pale calfskin hide drumhead
    for x, y in sorted(hide_mask):
        is_rim_edge = any(
            (x + dx, y + dy) not in hide_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        xl = hide_left_by_y[y]
        if y == 7:
            put(x, y, cream[1] if x == 7 else cream[2])
        elif x == xl and y <= 15:
            # Recessed top-left tuck shadow cast by the raised counterhoop
            put(x, y, cream[1] if y <= 12 else cream[2])
        elif is_rim_edge:
            if y >= 20:
                put(x, y, cream[2])
            else:
                put(x, y, cream[3])
        else:
            # Smooth warm calfskin gradient lit from top-left
            dist_light = math.hypot((x - 6.5) / 3.0, (y - 11.5) / 5.5)
            if dist_light < 0.62:
                col = cream[6]
            elif dist_light < 1.15:
                col = cream[5]
            elif dist_light < 1.65:
                col = cream[4]
            else:
                col = cream[3]
            put(x, y, col)

    # Subtle natural calfskin grain hint (no central spot to avoid eye pareidolia)
    put(7, 14, cream[4])
    put(8, 13, cream[5])

    # 5. Silver/steel tension claws & rods clamping the hoops
    # Top front claw + rod
    put(10, 6, steel[6])
    put(11, 6, steel[4])
    put(12, 6, steel[5])
    # Top rear claw
    put(23, 4, steel[5])
    put(24, 4, steel[4])

    # Upper-front claw + rod + lug casing
    put(12, 9, steel[6])
    put(13, 9, steel[4])
    put(14, 9, steel[4])
    put(15, 9, steel[5])
    put(13, 10, navy[1])
    put(14, 10, navy[1])
    put(15, 10, steel[1])
    # Upper-rear claw
    put(25, 8, steel[4])
    put(26, 8, steel[5])

    # Lower-front claw + short lug (clear of lightning bolt)
    put(13, 16, steel[5])
    put(14, 16, steel[3])
    put(15, 16, steel[4])
    put(14, 17, navy[0])
    put(15, 17, navy[0])
    # Lower-rear claw
    put(26, 15, steel[4])
    put(27, 15, steel[3])

    # Far-left rim claws gripping the outer hoop
    put(3, 9, steel[6])
    put(2, 10, steel[4])
    put(2, 18, steel[4])
    put(3, 19, steel[3])

    # 6. Bold white lightning bolt painted on the midnight-blue shell
    bolt_rows = {
        11: [(22, white[6]), (23, white[6]), (24, white[5])],
        12: [(21, white[6]), (22, white[6]), (23, coolwhite[4])],
        13: [(20, white[6]), (21, white[5]), (22, coolwhite[4])],
        14: [(19, white[6]), (20, white[5]), (21, coolwhite[4])],
        15: [
            (18, white[6]),
            (19, white[6]),
            (20, white[5]),
            (21, white[6]),
            (22, white[5]),
            (23, coolwhite[4]),
        ],
        16: [(20, white[5]), (21, coolwhite[4]), (22, coolwhite[3])],
        17: [(18, white[5]), (19, coolwhite[4]), (20, coolwhite[3])],
        18: [(16, white[5]), (17, coolwhite[4]), (18, coolwhite[3])],
        19: [(15, coolwhite[4]), (16, coolwhite[3])],
        20: [(14, coolwhite[4])],
    }
    # Crisp dark-blue contrast pocket around the Z-step corners
    put(18, 16, navy[1])
    put(19, 16, navy[1])
    put(22, 14, blue[2])
    put(23, 14, blue[2])
    for y, spans in bolt_rows.items():
        for x, col in spans:
            put(x, y, col)

    # 7. Front wooden cradle stand (mortise-and-tenon posts, horizontal beam, cradle chocks)
    # Left cradle saddle & front post (x=6..10, y=22..29)
    put(6, 22, wood[0])
    put(7, 22, wood[0])
    put(6, 23, wood[0])
    put(7, 23, cedar[5])
    put(8, 23, wood[0])
    put(6, 24, wood[0])
    put(7, 24, cedar[4])
    put(8, 24, cedar[3])
    put(9, 24, wood[0])
    for y in range(25, 29):
        put(6, y, wood[0])
        put(7, y, cedar[4] if y <= 26 else cedar[3])
        put(8, y, wood[4])
        put(9, y, wood[2])
    put(8, 27, wood[1])  # wooden joinery peg
    hline(6, 9, 29, wood[0])

    # Right cradle saddle & front post (x=20..25, y=21..29)
    put(24, 21, wood[0])
    put(25, 21, wood[0])
    put(23, 22, wood[0])
    put(24, 22, cedar[4])
    put(25, 22, wood[0])
    put(21, 23, wood[0])
    put(22, 23, cedar[4])
    put(23, 23, cedar[3])
    put(24, 23, wood[4])
    put(25, 23, wood[0])
    put(20, 24, wood[0])
    put(21, 24, cedar[4])
    put(22, 24, cedar[4])
    put(23, 24, wood[4])
    put(24, 24, wood[2])
    put(25, 24, wood[0])
    for y in range(25, 29):
        put(22, y, cedar[3])
        put(23, y, wood[4])
        put(24, y, wood[2])
        put(25, y, wood[0])
    put(23, 27, wood[1])  # wooden joinery peg
    hline(22, 25, 29, wood[0])

    # Continuous front horizontal wooden stretcher beam (x=10..21, y=25..28)
    hline(10, 21, 25, wood[0])
    for x in range(10, 22):
        put(x, 26, cedar[5] if x <= 16 else cedar[4])  # lit 3/4 top plane of beam
        put(x, 27, cedar[3] if x in (10, 11, 12, 15, 16) else wood[4])
        put(x, 28, wood[0])
    put(14, 27, wood[3])
    put(19, 27, wood[3])

    # 8. Bass drum mallet resting across the top plane of the shell
    # Contact shadow of mallet on the top blue shell
    for x in range(14, 21):
        if (x, 8) in cyl_mask:
            put(x, 8, navy[1])
    for x in range(21, 26):
        if (x, 9) in cyl_mask:
            put(x, 9, navy[1])

    # Turned wooden mallet shaft (x=18..26, y=5..8)
    for x in range(18, 22):
        put(x, 5, wood[0])
    put(18, 6, cedar[5])
    put(19, 6, cedar[5])
    put(20, 6, cedar[4])
    put(21, 6, cedar[4])
    for x in range(18, 21):
        put(x, 7, wood[0])
    put(21, 7, cedar[3])
    put(21, 8, wood[0])

    for x in range(22, 26):
        put(x, 6, wood[0])
        put(x, 8, wood[0])
    put(22, 7, cedar[4])
    put(23, 7, cedar[4])
    put(24, 7, cedar[3])
    put(25, 7, cedar[5])  # flared grip pommel
    put(26, 7, wood[0])

    # Plush round felt beater head (x=13..17, y=3..7)
    hline(14, 16, 3, cream[0])
    put(13, 4, cream[0])
    put(14, 4, white[6])
    put(15, 4, cream[6])
    put(16, 4, cream[4])
    put(17, 4, cream[0])

    put(13, 5, cream[0])
    put(14, 5, cream[6])
    put(15, 5, cream[5])
    put(16, 5, cream[3])
    put(17, 5, cream[1])

    put(13, 6, cream[0])
    put(14, 6, cream[4])
    put(15, 6, cream[3])
    put(16, 6, cream[2])
    put(17, 6, wood[1])

    hline(14, 16, 7, cream[0])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"Off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_thundercloud_bass_drum()
    verify_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-thundercloud-bass-drum.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()