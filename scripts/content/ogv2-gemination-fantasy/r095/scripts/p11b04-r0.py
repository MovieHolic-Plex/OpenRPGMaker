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
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, color)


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
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Forbidden pure black #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Off-palette color {(r, g, b)} at ({x}, {y})")


def draw_sunrise_travel_case():
    """
    32x32 rectangular travel suitcase seen from the front at a 3/4 top-down angle:
    - Clearly visible top plane (y=5..12, ~35% of box height) above front face (y=13..27)
      plus narrow receding right side face (x=24..27) for 3D depth.
    - Lid painted with a bold half sun and radiating rays in gold and red.
    - Single central brass latch (no twin clasps that could read as eyes).
    - Arched dark-brown leather handle mounted on top plane.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow underneath front and angled right side
    hline(img, 3, 25, 28, PAL["pavement"][1])
    hline(img, 4, 24, 28, PAL["asphalt"][0])
    hline(img, 5, 23, 29, PAL["pavement"][1])
    side_bottoms = [(24, 25), (25, 23), (26, 21), (27, 19)]
    for sx, yb in side_bottoms:
        px(img, sx, yb + 1, PAL["asphalt"][0])
        px(img, sx, yb + 2, PAL["pavement"][1])
        px(img, sx + 1, yb + 1, PAL["pavement"][1])

    # 2. Top plane (y=5..12): shifts right by 1px every 2 rows going upward
    for y in range(5, 13):
        shift = (13 - y + 1) // 2
        x_left = 3 + shift
        x_right = 23 + shift
        for x in range(x_left, x_right + 1):
            # Base golden case top plane with top-left lighting
            if y in (11, 12) and x < x_left + 13:
                c = PAL["yellow"][5]
            elif x > x_right - 5 or y <= 6:
                c = PAL["yellow"][3]
            else:
                c = PAL["yellow"][4]
            px(img, x, y, c)

        # Clamshell lid seam running across the middle of the top plane
        if y == 9:
            hline(img, x_left + 1, x_right - 1, y, PAL["wood"][1])
        elif y == 10:
            hline(img, x_left + 1, x_right - 2, y, PAL["yellow"][5])

        # Leather corner bindings wrapping onto top plane
        if y in (11, 12):
            for lx in range(x_left, x_left + 3):
                px(img, lx, y, PAL["wood"][4] if lx == x_left + 1 else PAL["wood"][3])
            for rx in range(x_right - 2, x_right + 1):
                px(img, rx, y, PAL["wood"][2])
        if y in (5, 6):
            for lx in range(x_left, x_left + 3):
                px(img, lx, y, PAL["wood"][3])
            for rx in range(x_right - 2, x_right + 1):
                px(img, rx, y, PAL["wood"][2])

        # Top plane outlines (material-specific dark outlines)
        if y == 5:
            for x in range(x_left, x_right + 1):
                is_leather = (x < x_left + 3) or (x > x_right - 3)
                px(img, x, y, PAL["wood"][0] if is_leather else PAL["yellow"][0])
        else:
            left_leather = y in (6, 11, 12)
            px(img, x_left, y, PAL["wood"][0] if left_leather else PAL["yellow"][0])
            # Right top ridge separating top plane from darker side face
            right_leather = y in (6, 11, 12)
            px(img, x_right, y, PAL["wood"][2] if right_leather else PAL["yellow"][2])

    # 3. Receding right side plane (x=24..27), shaded darker
    side_spans = {
        24: (11, 25),
        25: (9, 23),
        26: (7, 21),
        27: (5, 19),
    }
    for sx, (yt, yb) in side_spans.items():
        for y in range(yt + 1, yb):
            # Shaded golden side wall, darker toward bottom-right
            c = PAL["yellow"][2] if y < (yt + yb) // 2 else PAL["yellow"][1]
            # Leather corner wraps at top and bottom of the right side face
            if y <= yt + 2 or y >= yb - 2:
                c = PAL["wood"][2] if y <= yt + 2 else PAL["wood"][1]
            # Vertical clamshell lid seam down column x=25
            if sx == 25:
                c = PAL["wood"][0]
            px(img, sx, y, c)
        # Bottom diagonal outline of side face
        px(img, sx, yb, PAL["wood"][0])

    # Far-right vertical outline at x=27
    for y in range(5, 20):
        is_leather = (y <= 8) or (y >= 16)
        px(img, 27, y, PAL["wood"][0] if is_leather else PAL["yellow"][0])

    # 4. Front face frame (x=3..23, y=13..27)
    rect(img, 3, 13, 23, 27, PAL["yellow"][3])
    # Top-left lit golden frame bevels
    hline(img, 4, 22, 13, PAL["yellow"][5])
    hline(img, 4, 22, 14, PAL["yellow"][4])
    vline(img, 4, 14, 26, PAL["yellow"][4])
    # Shaded right & bottom golden frame bevels
    vline(img, 22, 14, 26, PAL["yellow"][2])
    vline(img, 23, 14, 26, PAL["yellow"][1])
    hline(img, 4, 22, 26, PAL["yellow"][2])
    # Front outer outlines
    vline(img, 3, 13, 27, PAL["yellow"][0])
    hline(img, 3, 23, 27, PAL["yellow"][0])

    # 5. Painted lid mural (x=5..21, y=15..25): half sun & rays in gold and red
    cx, cy = 13.0, 25.3
    for y in range(15, 26):
        for x in range(5, 22):
            dx = x - cx
            dy = cy - y
            dist = math.hypot(dx, dy)
            if dist <= 2.3:
                c = PAL["yellow"][5] if dx <= 0 else PAL["yellow"][4]
            elif dist <= 3.7:
                c = PAL["yellow"][4] if dx <= 0.5 else PAL["yellow"][3]
            elif dist <= 4.7:
                # Warm red-orange rim outlining the rising half-sun disc
                c = PAL["red"][4] if dx < -0.5 else (PAL["red"][3] if dx <= 1.5 else PAL["red"][2])
            else:
                angle = math.degrees(math.atan2(dy, dx))
                # 7 bold alternating rays across 0..180 degrees (even=gold, odd=red)
                sector = min(6, max(0, int(angle / (180.0 / 7.0))))
                if sector % 2 == 0:
                    if sector >= 4:
                        c = PAL["yellow"][5] if dist < 7.5 else PAL["yellow"][4]
                    elif sector == 2:
                        c = PAL["yellow"][4] if y > 16 else PAL["yellow"][3]
                    else:
                        c = PAL["yellow"][3] if dist < 8.0 else PAL["orange"][4]
                else:
                    if sector == 5:
                        c = PAL["red"][4] if dist < 8.5 else PAL["red"][3]
                    elif sector == 3:
                        c = PAL["red"][3] if dx <= 0 else PAL["red"][2]
                    else:
                        c = PAL["red"][2] if dist < 8.5 else PAL["red"][1]

            # Subtle recessed top/left shadow under lid frame lip
            if y == 15:
                if c in (PAL["yellow"][5], PAL["yellow"][4]):
                    c = PAL["yellow"][3]
                elif c in (PAL["red"][4], PAL["red"][3]):
                    c = PAL["red"][2]
            px(img, x, y, c)

    # Thin inner frame border at bottom of painted panel
    hline(img, 5, 21, 25, PAL["yellow"][2])
    for x in range(10, 17):
        # Keep the glowing half-sun flush with the bottom rim
        px(img, x, 25, PAL["yellow"][5] if x <= 13 else PAL["yellow"][4])
    px(img, 9, 25, PAL["red"][3])
    px(img, 17, 25, PAL["red"][2])

    # 6. Reinforced brown leather corner guards on front face (no eye-like rivets)
    # Top-left corner (3..5, 13..15)
    rect(img, 3, 13, 5, 15, PAL["wood"][3])
    px(img, 3, 13, PAL["wood"][0])
    px(img, 3, 14, PAL["wood"][0])
    px(img, 3, 15, PAL["wood"][0])
    px(img, 4, 13, PAL["wood"][4])
    px(img, 5, 13, PAL["wood"][4])
    px(img, 4, 14, PAL["wood"][5])
    px(img, 6, 13, PAL["wood"][2])
    px(img, 3, 16, PAL["wood"][0])
    px(img, 4, 16, PAL["wood"][2])

    # Top-right front corner (21..23, 13..15)
    rect(img, 21, 13, 23, 15, PAL["wood"][2])
    px(img, 21, 13, PAL["wood"][3])
    px(img, 22, 13, PAL["wood"][3])
    px(img, 23, 13, PAL["wood"][1])
    px(img, 23, 14, PAL["wood"][1])
    px(img, 23, 15, PAL["wood"][1])
    px(img, 20, 13, PAL["wood"][2])
    px(img, 23, 16, PAL["wood"][1])

    # Bottom-left corner (3..5, 25..27)
    rect(img, 3, 25, 5, 27, PAL["wood"][2])
    px(img, 4, 25, PAL["wood"][3])
    vline(img, 3, 24, 27, PAL["wood"][0])
    hline(img, 3, 6, 27, PAL["wood"][0])
    px(img, 4, 24, PAL["wood"][2])
    px(img, 6, 26, PAL["wood"][1])

    # Bottom-right front corner (21..23, 25..27)
    rect(img, 21, 25, 23, 27, PAL["wood"][1])
    px(img, 21, 25, PAL["wood"][2])
    hline(img, 20, 23, 27, PAL["wood"][0])
    px(img, 23, 24, PAL["wood"][1])
    px(img, 20, 26, PAL["wood"][1])

    # 7. ONE single central brass latch straddling top-front rim (x=11..15, y=12..16)
    hline(img, 12, 14, 12, PAL["yellow"][0])
    px(img, 11, 13, PAL["yellow"][0])
    px(img, 12, 13, PAL["yellow"][5])
    px(img, 13, 13, PAL["yellow"][5])
    px(img, 14, 13, PAL["yellow"][4])
    px(img, 15, 13, PAL["yellow"][0])

    px(img, 11, 14, PAL["yellow"][0])
    px(img, 12, 14, PAL["yellow"][5])
    px(img, 13, 14, PAL["yellow"][4])
    px(img, 14, 14, PAL["yellow"][3])
    px(img, 15, 14, PAL["yellow"][0])

    px(img, 11, 15, PAL["yellow"][0])
    px(img, 12, 15, PAL["yellow"][3])
    px(img, 13, 15, PAL["wood"][0])  # central keyhole slot
    px(img, 14, 15, PAL["yellow"][2])
    px(img, 15, 15, PAL["yellow"][0])

    hline(img, 12, 14, 16, PAL["yellow"][0])

    # 8. Leather handle on top plane (x=11..19, y=3..8) with visible gap underneath
    # Subtle shadow cast onto top plane under the handle arch
    hline(img, 13, 17, 7, PAL["yellow"][2])
    # Brass D-ring mounts at ends of handle
    px(img, 11, 7, PAL["yellow"][0])
    px(img, 12, 7, PAL["yellow"][5])
    px(img, 11, 8, PAL["yellow"][0])
    px(img, 12, 8, PAL["yellow"][3])

    px(img, 18, 7, PAL["yellow"][4])
    px(img, 19, 7, PAL["yellow"][0])
    px(img, 18, 8, PAL["yellow"][2])
    px(img, 19, 8, PAL["yellow"][0])

    # Arched dark-brown leather grip
    hline(img, 13, 17, 3, PAL["wood"][0])
    px(img, 12, 4, PAL["wood"][0])
    hline(img, 13, 16, 4, PAL["wood"][5])
    px(img, 17, 4, PAL["wood"][3])
    px(img, 18, 4, PAL["wood"][0])

    px(img, 11, 5, PAL["wood"][0])
    px(img, 12, 5, PAL["wood"][4])
    hline(img, 13, 16, 5, PAL["wood"][3])
    px(img, 17, 5, PAL["wood"][2])
    px(img, 18, 5, PAL["wood"][1])
    px(img, 19, 5, PAL["wood"][0])

    px(img, 11, 6, PAL["wood"][0])
    px(img, 12, 6, PAL["wood"][3])
    hline(img, 13, 17, 6, PAL["wood"][0])
    px(img, 18, 6, PAL["wood"][2])
    px(img, 19, 6, PAL["wood"][0])

    return img


def draw_wind_up_cloud_clock():
    """
    32x32 round alarm clock in a puffy blue cloud case in 3/4 top-down view:
    - NO FEET: flat resting cloud base sitting directly on contact shadow.
    - Clearly visible puffy 3/4 top plane (y=6..12) above front face (y=13..27).
    - Clear round cream clock face with brass bezel, hour ticks, and two distinct hands.
    - Two small brass alarm bells angled on top with central steel hammer striker.
    - Separate butterfly-shaped brass winding key lying flat beside it on the right.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under both the cloud clock and the key beside it
    hline(img, 2, 20, 28, PAL["pavement"][1])
    hline(img, 4, 18, 28, PAL["asphalt"][0])
    hline(img, 5, 17, 29, PAL["pavement"][1])

    # Contact shadow for lying brass winding key (x=22..30, y=26..29)
    hline(img, 23, 25, 27, PAL["asphalt"][0])
    px(img, 22, 27, PAL["pavement"][1])
    hline(img, 25, 29, 29, PAL["asphalt"][0])
    px(img, 24, 29, PAL["pavement"][1])
    px(img, 30, 29, PAL["pavement"][1])
    hline(img, 26, 29, 30, PAL["pavement"][1])

    # 2. Puffy blue cloud case mask (x=1..21, y=6..27), flat bottom at y=27 (NO feet)
    puffs = [
        (11.0, 10.5, 4.5),  # top-center crown puff
        (6.5, 12.0, 4.0),   # upper-left top/shoulder puff
        (15.5, 12.0, 4.0),  # upper-right top/shoulder puff
        (5.0, 18.0, 4.0),   # mid-left puff
        (16.8, 17.8, 3.8),  # mid-right puff
        (6.0, 23.2, 4.0),   # lower-left base puff
        (11.0, 23.5, 4.4),  # lower-center base puff
        (15.6, 23.2, 3.8),  # lower-right base puff
        (11.0, 18.2, 7.2),  # central solid core
    ]

    mask = set()
    for y in range(6, 28):
        for x in range(1, 22):
            for cx, cy, r in puffs:
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    mask.add((x, y))
                    break

    # Ensure flat, stable tabletop resting base across y=26..27 without feet
    for x in range(4, 18):
        mask.add((x, 26))
        mask.add((x, 27))
    for x in (3, 18):
        mask.add((x, 26))
        mask.discard((x, 27))
    for x in (1, 2, 19, 20, 21):
        mask.discard((x, 27))

    # Scalloped 3/4 front-top ridge separating top plane from front face
    def ridge_y(x):
        if 9 <= x <= 13:
            return 11
        if 7 <= x <= 15:
            return 12
        if 4 <= x <= 18:
            return 13
        return 14

    for (x, y) in mask:
        is_outline = any(
            (x + dx, y + dy) not in mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, PAL["blue"][0])
            continue

        ry = ridge_y(x)
        if y < ry:
            # Visible 3/4 top plane of the puffy cloud case
            c = PAL["blue"][5] if x <= 14 else PAL["blue"][4]
            px(img, x, y, c)
        elif y == ry:
            # Bright top-front bevel crest catching top-left light
            c = PAL["coolwhite"][4] if x <= 13 else PAL["blue"][5]
            px(img, x, y, c)
        else:
            # Front and side cloud billows shaded from top-left to bottom-right
            if x <= 4 and y <= 21:
                c = PAL["blue"][4]
            elif (x >= 18 and y >= 16) or (y == 26 and x >= 10) or (x >= 16 and y >= 24):
                c = PAL["blue"][1]
            elif x >= 16 or y >= 24:
                c = PAL["blue"][2]
            else:
                c = PAL["blue"][3]
            px(img, x, y, c)

    # Subtle sculpted cloud puff overlap creases on top plane & front cheeks
    px(img, 7, 9, PAL["blue"][3])
    px(img, 8, 10, PAL["blue"][4])
    px(img, 15, 9, PAL["blue"][3])
    px(img, 14, 10, PAL["blue"][3])
    px(img, 3, 20, PAL["blue"][2])
    px(img, 4, 20, PAL["blue"][2])
    px(img, 2, 16, PAL["coolwhite"][4])
    px(img, 3, 15, PAL["blue"][5])
    px(img, 18, 20, PAL["blue"][1])
    px(img, 17, 20, PAL["blue"][2])

    # 3. Two small alarm bells on top + central steel T-hammer striker (y=2..8)
    # Mounting pegs
    px(img, 7, 7, PAL["steel"][3])
    px(img, 7, 8, PAL["steel"][1])
    px(img, 15, 7, PAL["steel"][2])
    px(img, 15, 8, PAL["steel"][1])

    # Central alarm striker post and hammer T-bar
    px(img, 11, 2, PAL["steel"][0])
    px(img, 9, 3, PAL["steel"][0])
    px(img, 10, 3, PAL["steel"][5])
    px(img, 11, 3, PAL["steel"][4])
    px(img, 12, 3, PAL["steel"][2])
    px(img, 13, 3, PAL["steel"][0])
    px(img, 11, 4, PAL["steel"][4])
    px(img, 11, 5, PAL["steel"][3])
    px(img, 11, 6, PAL["steel"][1])

    # Left small brass bell (tilted 45 deg top-left, x=3..8, y=2..7)
    left_bell = {
        (4, 2): PAL["yellow"][0],
        (4, 3): PAL["yellow"][0], (5, 3): PAL["yellow"][5], (6, 3): PAL["yellow"][4], (7, 3): PAL["yellow"][0],
        (3, 4): PAL["yellow"][0], (4, 4): PAL["yellow"][5], (5, 4): PAL["yellow"][5],
        (6, 4): PAL["yellow"][4], (7, 4): PAL["yellow"][3], (8, 4): PAL["yellow"][0],
        (3, 5): PAL["yellow"][0], (4, 5): PAL["yellow"][4], (5, 5): PAL["yellow"][3],
        (6, 5): PAL["yellow"][2], (7, 5): PAL["yellow"][1], (8, 5): PAL["yellow"][0],
        (3, 6): PAL["yellow"][0], (4, 6): PAL["yellow"][2], (5, 6): PAL["yellow"][1], (6, 6): PAL["yellow"][0],
        (4, 7): PAL["yellow"][0],
    }
    for (bx, by), col in left_bell.items():
        px(img, bx, by, col)

    # Right small brass bell (tilted 45 deg top-right, x=14..19, y=2..7)
    right_bell = {
        (18, 2): PAL["yellow"][0],
        (15, 3): PAL["yellow"][0], (16, 3): PAL["yellow"][5], (17, 3): PAL["yellow"][4], (18, 3): PAL["yellow"][0],
        (14, 4): PAL["yellow"][0], (15, 4): PAL["yellow"][4], (16, 4): PAL["yellow"][4],
        (17, 4): PAL["yellow"][3], (18, 4): PAL["yellow"][2], (19, 4): PAL["yellow"][0],
        (14, 5): PAL["yellow"][0], (15, 5): PAL["yellow"][1], (16, 5): PAL["yellow"][2],
        (17, 5): PAL["yellow"][3], (18, 5): PAL["yellow"][2], (19, 5): PAL["yellow"][0],
        (16, 6): PAL["yellow"][0], (17, 6): PAL["yellow"][1], (18, 6): PAL["yellow"][2], (19, 6): PAL["yellow"][0],
        (18, 7): PAL["yellow"][0],
    }
    for (bx, by), col in right_bell.items():
        px(img, bx, by, col)

    # 4. Round clock bezel, cream dial, tick marks, and two clear hands (center 11, 19)
    dcx, dcy = 11, 19
    for y in range(13, 26):
        for x in range(5, 18):
            dx = x - dcx
            dy = y - dcy
            dist = math.hypot(dx, dy)
            if dist <= 4.45:
                # Cream dial face with subtle recessed shadow under upper-left bezel rim
                if y == 15 or (x == 7 and y <= 19) or (x == 8 and y == 16):
                    c = PAL["cream"][3]
                elif dx + dy >= 1:
                    c = PAL["cream"][6]
                else:
                    c = PAL["cream"][5]
                px(img, x, y, c)
            elif dist <= 5.45:
                # Polished brass bezel ring
                if dx + dy <= -2:
                    c = PAL["yellow"][5]
                elif dx + dy <= 1:
                    c = PAL["yellow"][4]
                elif dx + dy <= 4:
                    c = PAL["yellow"][3]
                else:
                    c = PAL["yellow"][2]
                px(img, x, y, c)
            elif dist <= 6.25:
                # Dark brass bezel outline
                px(img, x, y, PAL["yellow"][0])

    # Subtle glass glint on upper-left dial
    px(img, 8, 17, PAL["white"][6])
    px(img, 9, 16, PAL["white"][6])

    # Cardinal & diagonal hour tick marks inside the dial rim
    px(img, 11, 15, PAL["cream"][1])  # 12 o'clock
    px(img, 15, 19, PAL["cream"][1])  # 3 o'clock
    px(img, 11, 23, PAL["cream"][1])  # 6 o'clock
    px(img, 7, 19, PAL["cream"][1])   # 9 o'clock
    px(img, 13, 16, PAL["cream"][3])
    px(img, 14, 17, PAL["cream"][3])
    px(img, 13, 22, PAL["cream"][3])
    px(img, 9, 22, PAL["cream"][3])

    # Two unmistakable clock hands (minute hand up to 12, shorter hour hand to 3)
    vline(img, 11, 16, 19, PAL["ink"][0])  # longer minute hand
    hline(img, 11, 13, 19, PAL["ink"][0])  # shorter hour hand

    # 5. Brass butterfly winding key lying flat beside the clock (x=22..30, y=20..28)
    # Cylindrical winding stem pointing left (x=22..25, y=23..26)
    hline(img, 23, 25, 23, PAL["yellow"][0])
    px(img, 22, 24, PAL["yellow"][0])
    px(img, 23, 24, PAL["yellow"][5])
    px(img, 24, 24, PAL["yellow"][4])
    px(img, 25, 24, PAL["yellow"][4])

    px(img, 22, 25, PAL["yellow"][0])  # hollow socket tip outline
    px(img, 23, 25, PAL["yellow"][3])
    px(img, 24, 25, PAL["yellow"][3])
    px(img, 25, 25, PAL["yellow"][5])

    px(img, 22, 26, PAL["yellow"][0])
    hline(img, 23, 25, 26, PAL["yellow"][0])

    # Upper butterfly wing loop (x=25..30, y=20..24) with open hole
    hline(img, 26, 29, 20, PAL["yellow"][0])
    px(img, 25, 21, PAL["yellow"][0])
    px(img, 26, 21, PAL["yellow"][5])
    px(img, 27, 21, PAL["yellow"][5])
    px(img, 28, 21, PAL["yellow"][4])
    px(img, 29, 21, PAL["yellow"][3])
    px(img, 30, 21, PAL["yellow"][0])

    px(img, 25, 22, PAL["yellow"][0])
    px(img, 26, 22, PAL["yellow"][4])
    px(img, 27, 22, PAL["yellow"][0])
    px(img, 28, 22, PAL["pavement"][1])  # visible ground shadow inside upper loop hole
    px(img, 29, 22, PAL["yellow"][3])
    px(img, 30, 22, PAL["yellow"][0])

    px(img, 26, 23, PAL["yellow"][3])
    px(img, 27, 23, PAL["pavement"][1])  # hole interior
    px(img, 28, 23, PAL["yellow"][1])
    px(img, 29, 23, PAL["yellow"][2])
    px(img, 30, 23, PAL["yellow"][0])

    # Central pinched waist between butterfly wings
    px(img, 26, 24, PAL["yellow"][4])
    hline(img, 27, 29, 24, PAL["yellow"][0])

    # Lower butterfly wing loop (x=25..30, y=25..28) with open hole & 3D thickness
    px(img, 26, 25, PAL["yellow"][5])
    px(img, 27, 25, PAL["yellow"][4])
    px(img, 28, 25, PAL["yellow"][4])
    px(img, 29, 25, PAL["yellow"][3])
    px(img, 30, 25, PAL["yellow"][0])

    px(img, 25, 26, PAL["yellow"][0])
    px(img, 26, 26, PAL["yellow"][3])
    px(img, 27, 26, PAL["pavement"][1])  # visible ground shadow inside lower loop hole
    px(img, 28, 26, PAL["pavement"][1])
    px(img, 29, 26, PAL["yellow"][3])
    px(img, 30, 26, PAL["yellow"][0])

    px(img, 25, 27, PAL["yellow"][0])
    px(img, 26, 27, PAL["yellow"][2])
    px(img, 27, 27, PAL["yellow"][4])
    px(img, 28, 27, PAL["yellow"][3])
    px(img, 29, 27, PAL["yellow"][2])
    px(img, 30, 27, PAL["yellow"][0])

    hline(img, 26, 29, 28, PAL["yellow"][0])
    px(img, 27, 28, PAL["yellow"][1])
    px(img, 28, 28, PAL["yellow"][1])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-sunrise-travel-case": draw_sunrise_travel_case(),
        "fa-wind-up-cloud-clock": draw_wind_up_cloud_clock(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()