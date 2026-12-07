import os
import sys
from PIL import Image

PALETTE_RAW = {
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
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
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


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()
}
VALID_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def verify_and_save(img, out_path):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Invalid RGB {(r,g,b)} at ({x},{y})")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "PNG")


def draw_folding_depth_rule():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    Y = PAL["yellow"]
    S = PAL["steel"]
    SH = PAL["asphalt"][0]  # opaque contact shadow

    # Flat diagonal folding brass rule lying across the 32x16 tile with ONE gentle bend in the middle.
    # Left arm (x=1..15) slopes gently down-right: y_top(x) rises from 3 to 6.
    # Middle hinge at x=15..17, y=6..12.
    # Right arm (x=16..30) runs nearly horizontal / very slightly shifted: y_top(x) from 6 to 4 or 6 to 7.
    # Let's make a clear single obtuse bend in the middle:
    # Left half (x=1..15): goes from top-left (x=1, y_top=2) down to center bend (x=15, y_top=7).
    # Right half (x=16..30): goes from center bend (x=16, y_top=7) horizontally/slightly up-right to (x=30, y_top=5) or down-right to (x=30, y_top=8).
    # Wait: "lying flat diagonally across the tile with one bend in the middle, tick marks along it, no upward points at all".
    # If left half goes from y_top=2 (at x=1) to y_top=6 (at x=15), and right half goes from y_top=6 (at x=16) to y_top=7 (at x=30),
    # that forms a single long ruler lying flat diagonally from top-left (y=2..8) to bottom-right (y=7..13) with a clear bend at x=15..16!
    # Let's check heights so there are zero upward points:
    # At x=1..15: y_top monotonically increases from 2 to 6:
    #   x=1..3: y_top = 2
    #   x=4..6: y_top = 3
    #   x=7..9: y_top = 4
    #   x=10..12: y_top = 5
    #   x=13..15: y_top = 6
    # At x=16..30: after the bend at x=15..16, the second half runs flat/slightly angled to x=30:
    #   x=16..20: y_top = 6
    #   x=21..25: y_top = 7
    #   x=26..30: y_top = 8
    # Let's check if the bend is clearly visible!
    # Slope 1: drops 4 px over 14 px (steep diagonal).
    # Slope 2: drops 2 px over 15 px (nearly horizontal).
    # Or even better:
    # Left arm (x=1..15) is horizontal (y_top=3), and at the central pivot (x=15..16) it bends down-right to (x=30, y_top=8)!
    # Let's verify: if left arm (x=1..15) is at y_top=3 (or 3 to 4), and at x=15..16 it bends down-right to y_top=8 at x=30:
    # Does it have any upward points? None at all! The highest point is the flat left arm at y=3, then it bends downward at the middle pivot and slopes down to y=8 at the right end.
    # Let's check thickness in 3/4 view:
    # Each brass strip has:
    # - 1px dark brass back outline: Y[0]
    # - 3px broad flat top plane: Y[4] / Y[5] (with graduations/tick marks in Y[1]/Y[0])
    # - 1px bright front bevel/highlight or mid-tone: Y[3]
    # - 2px front thickness face showing depth & near-edge shallow notches: Y[2] and Y[1]
    # - 1px bottom outline: Y[0]
    # - 1px contact shadow below: SH
    # Total vertical height of strip at any x = 7 px (+ 1px shadow = 8 px).
    # From y=2 to y=14, it spans 30x13 px of the 32x16 canvas!

    def get_y_top(x):
        if x <= 8:
            return 2
        elif x <= 15:
            return 3
        elif x <= 18:
            return 4
        elif x <= 21:
            return 5
        elif x <= 24:
            return 6
        elif x <= 27:
            return 7
        else:
            return 8

    # First draw contact shadow under the entire ruler
    for x in range(2, 31):
        yt = get_y_top(x)
        yb = yt + 6
        if yb + 1 < 16:
            px[x, yb + 1] = SH
    px[31, get_y_top(30) + 6] = SH

    # Draw the brass body of the ruler from x=1 to x=30
    for x in range(1, 31):
        yt = get_y_top(x)

        # Left and right end caps
        if x == 1:
            for y in range(yt, yt + 7):
                px[x, y] = Y[0] if y in (yt, yt + 6) else S[1]
            continue
        if x == 30:
            for y in range(yt, yt + 7):
                px[x, y] = Y[0] if y in (yt, yt + 6) else S[0]
            continue

        # Brass strip cross-section (7px tall: yt .. yt+6)
        # yt+0: top/back dark brass edge (Y[0])
        # yt+1: top face upper row (Y[5] on left lit side, Y[4] on right angled side)
        # yt+2: top face mid row (Y[4] on left, Y[3] on right)
        # yt+3: top face lower row / near edge of top plane with tick marks
        # yt+4: front vertical face upper row (Y[2] / Y[3])
        # yt+5: front vertical face lower row (Y[1] / Y[2]) with evenly spaced notch indents
        # yt+6: bottom dark brass outline (Y[0])

        is_left_arm = x <= 15
        px[x, yt] = Y[0]

        # Top surface shading (light from top-left)
        px[x, yt + 1] = Y[5] if is_left_arm else Y[4]
        px[x, yt + 2] = Y[4] if is_left_arm else Y[3]
        px[x, yt + 3] = Y[3] if is_left_arm else Y[2]

        # Tick marks along the top plane (every 2 pixels, major tick every 4 pixels)
        if x not in (14, 15, 16, 17) and x % 2 == 0:
            px[x, yt + 3] = Y[1]
            if x % 4 == 0:
                px[x, yt + 2] = Y[1]

        # Front vertical face (3/4 depth)
        px[x, yt + 4] = Y[2] if is_left_arm else Y[1]
        px[x, yt + 5] = Y[1]
        px[x, yt + 6] = Y[0]

        # Evenly spaced shallow notches along the near edge (every 4 pixels)
        if x not in (14, 15, 16, 17) and x % 4 == 0:
            px[x, yt + 4] = Y[0]
            px[x, yt + 5] = Y[0]

        # Subtle seam line across the strip at quarter-length joints (x=8, x=23)
        if x in (8, 23):
            px[x, yt + 1] = Y[2]
            px[x, yt + 2] = Y[1]
            px[x, yt + 3] = Y[1]
            px[x, yt + 4] = Y[0]

    # Steel end-cap bindings at x=2 and x=29
    for x in (2, 29):
        yt = get_y_top(x)
        px[x, yt] = S[0]
        px[x, yt + 1] = S[5] if x == 2 else S[4]
        px[x, yt + 2] = S[4] if x == 2 else S[3]
        px[x, yt + 3] = S[3] if x == 2 else S[2]
        px[x, yt + 4] = S[2] if x == 2 else S[1]
        px[x, yt + 5] = S[1]
        px[x, yt + 6] = S[0]

    # Round steel pivot rivets on top at the two secondary joints (x=8, x=23)
    for cx in (8, 23):
        yt = get_y_top(cx)
        px[cx - 1, yt + 2] = S[1]
        px[cx, yt + 1] = S[5]
        px[cx, yt + 2] = S[4]
        px[cx + 1, yt + 2] = S[1]
        px[cx, yt + 3] = S[0]

    # Main central round steel hinge pivot at the middle bend (x=14..17, y=3..9)
    # Draw a crisp round steel pivot disk sitting flat on the bend
    hinge_pixels = {
        (15, 3): S[0],
        (16, 3): S[0],
        (14, 4): S[0],
        (15, 4): S[6],
        (16, 4): S[4],
        (17, 4): S[0],
        (14, 5): S[1],
        (15, 5): S[5],
        (16, 5): S[3],
        (17, 5): S[1],
        (14, 6): S[0],
        (15, 6): S[2],
        (16, 6): S[1],
        (17, 6): S[0],
        (15, 7): S[0],
        (16, 7): S[0],
        # Front edge of the central brass/steel knuckle joint
        (15, 8): Y[1],
        (16, 8): Y[1],
        (15, 9): Y[0],
        (16, 9): Y[0],
    }
    for (hx, hy), col in hinge_pixels.items():
        px[hx, hy] = col

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]

    sprite = draw_folding_depth_rule()
    verify_and_save(sprite, os.path.join(out_dir, "fa-folding-depth-rule.png"))


if __name__ == "__main__":
    main()