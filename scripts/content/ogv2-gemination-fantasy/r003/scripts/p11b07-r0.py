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
    "maple": [
        "#2c1024",
        "#4c1428",
        "#701c2c",
        "#942c30",
        "#b44c3c",
        "#d07850",
    ],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": [
        "#604034",
        "#7e5c44",
        "#8d6b4f",
        "#9c7a5a",
        "#a98866",
        "#b89a78",
    ],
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp_colors in PALETTE.values():
    for c in ramp_colors:
        rgba = hex_to_rgba(c)
        ALLOWED_RGB.add(rgba[:3])


def get_color(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def draw_willow_knee_harp():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    # Color bindings for clear pixel map
    # Shadow: ink
    s0 = get_color("ink", 0)
    s1 = get_color("ink", 1)

    # Honey-colored willow wood & wooden elliptical foot: floorwood + yellow
    w0 = get_color("floorwood", 0)  # Darkest outline (#3c1e24)
    w1 = get_color("floorwood", 1)  # Deep shadow (#5c3020)
    w2 = get_color("floorwood", 2)  # Dark honey (#804818)
    w3 = get_color("floorwood", 3)  # Mid warm honey (#a4662c)
    w4 = get_color("floorwood", 4)  # Bright honey (#c48a48)
    w5 = get_color("floorwood", 5)  # Lightest honey highlight (#dcb070)

    y0 = get_color("yellow", 0)  # Tuning pegs / dark gold (#4a3020)
    y3 = get_color("yellow", 3)  # Warm golden sheen (#d4ac38)
    y4 = get_color("yellow", 4)  # Bright gold tip/pegs (#ecd060)

    # Leaf crown at the crest of the willow neck: foliage
    f0 = get_color("foliage", 0)  # Leaf outline (#0e2024)
    f1 = get_color("foliage", 1)  # Deep leaf shadow (#163428)
    f2 = get_color("foliage", 2)  # Mid dark leaf (#204c2c)
    f3 = get_color("foliage", 3)  # Mid leaf green (#2f6a36)
    f4 = get_color("foliage", 4)  # Bright leaf green (#4b8c3c)
    f5 = get_color("foliage", 5)  # Leaf vein highlight (#73b83e)
    f6 = get_color("foliage", 6)  # Leaf tip highlight (#a4d468)

    # Deep green soundbox facing forward (structured lacquered box, not a blob): green
    g0 = get_color("green", 0)  # Soundbox outline & soundhole (#0e2a2c)
    g1 = get_color("green", 1)  # Right side plane / dark shade (#164838)
    g2 = get_color("green", 2)  # Front face lower/mid shade (#247048)
    g3 = get_color("green", 3)  # Front face lit & top plane (#3c9858)
    g4 = get_color("green", 4)  # Soundboard bevel highlight (#68bc74)

    # Pale harp strings fanning down: cream
    c2 = get_color("cream", 2)  # String base anchor shadow (#ab9a78)
    c4 = get_color("cream", 4)  # String mid tone (#e4d6a8)
    c5 = get_color("cream", 5)  # String lit (#f2e8c4)
    c6 = get_color("cream", 6)  # String top-left glint (#faf3dc)

    _ = None

    # 16x32 pixel layout
    # Structure from top to bottom:
    # - Rows 1..6: Sprouting willow leaf crown at the top-right crest & high arching honey-wood neck (3/4 top plane visible)
    # - Rows 7..16: Curved honey willow pillar on the left (x=1..4) with 3/4 top/front planes, clearly separated from 3 distinct pale strings (x=6, 8, 10) across open air
    # - Rows 17..24: Structured geometric 3/4 deep green trapezoidal soundbox (visible top plane rows 17-19, front soundboard with honey wood bridge & dark soundhole rows 20-23, distinct right side depth plane)
    # - Rows 24..29: Honey-wood knee stem connecting cleanly into a flat wooden foot whose top surface clearly reads as a 12px-wide horizontal 3/4 ellipse (rows 25-28), plus front thickness and opaque contact shadow (row 30)
    grid = [
        # Row 0: 1px top margin
        [_, _, _, _, _, _, _, _, _, _, _, _, _, _, _, _],
        # Row 1: Top edge of sweeping willow arch & sprouting leaf tip
        [_, _, _, _, w0, w0, w0, w0, _, _, _, f0, f0, f0, _, _],
        # Row 2: Top plane of honey willow neck (w5/w4) + leaf crown top plane (f6/f5/f4)
        [_, _, _, w0, w5, w5, w4, w4, w0, f0, f0, f5, f6, f4, f0, _],
        # Row 3: Arch curves down-left; front face of neck + tuning pegs (y4) + leaf blade with midrib vein
        [_, _, w0, w5, w4, w3, w2, y4, w3, f0, f4, f5, f3, f2, f0, _],
        # Row 4: Left shoulder of willow pillar + underside of neck arch + lower leaf edge
        [_, w0, w5, w4, w2, w0, w0, w1, y4, w2, f0, f2, f1, f0, _, _],
        # Row 5: Pillar top-left highlight & strings emerging below tuning pegs
        [_, w0, w5, w4, w2, w0, c6, w0, c5, w1, y4, f0, f0, _, _, _],
        # Row 6: Pillar curves down; 3 pale strings (x=6, 8, 10) separated by open transparent space
        [_, w0, w5, w3, w1, _, c6, _, c5, _, c4, w0, _, _, _, _],
        # Row 7: Pillar + 3 pale vertical strings
        [_, w0, w5, w3, w0, _, c6, _, c5, _, c4, _, _, _, _, _],
        # Row 8: Pillar + 3 pale strings
        [_, w0, w4, w3, w0, _, c6, _, c5, _, c4, _, _, _, _, _],
        # Row 9: Pillar with subtle carved honey-gold band + 3 pale strings
        [_, w0, w5, y3, w0, _, c5, _, c5, _, c4, _, _, _, _, _],
        # Row 10: Pillar + 3 pale strings
        [_, w0, w4, w3, w0, _, c5, _, c5, _, c4, _, _, _, _, _],
        # Row 11: Pillar + 3 pale strings
        [_, w0, w4, w2, w0, _, c5, _, c4, _, c4, _, _, _, _, _],
        # Row 12: Pillar begins gentle inward curve toward soundbox knee + 3 strings
        [_, w0, w4, w3, w0, _, c5, _, c4, _, c4, _, _, _, _, _],
        # Row 13: Pillar steps right + 3 strings
        [_, _, w0, w5, w3, w0, c5, _, c4, _, c4, _, _, _, _, _],
        # Row 14: Pillar + 3 strings fanning slightly toward soundbox
        [_, _, w0, w4, w3, w0, c5, _, c4, _, c4, _, _, _, _, _],
        # Row 15: Pillar knee joint + 3 strings
        [_, _, w0, w4, w2, w0, _, c5, _, c4, _, c4, _, _, _, _],
        # Row 16: Pillar meets top-left corner of soundbox; strings enter top deck
        [_, _, _, w0, w4, w2, g0, c5, g0, c4, g0, c4, g0, _, _, _],
        # Row 17: 3/4 Top plane of deep green soundbox (brightly lit top surface) + string anchor bridge pins
        [_, _, _, w0, w4, g0, g4, c2, g4, c2, g4, c2, g3, g0, _, _],
        # Row 18: Lower half of 3/4 top deck of soundbox + willow frame wrapping left side
        [_, _, _, w0, w3, g0, g4, g4, g3, g3, g3, g2, g2, g0, _, _],
        # Row 19: Sharp front bevel edge separating top plane from front face + right depth plane (g1)
        [_, _, _, _, w0, g0, g3, g4, w4, w3, g3, g2, g1, g0, _, _],
        # Row 20: Front face of soundbox with honey-wood string rib & dark acoustic soundhole
        [_, _, _, _, w0, g0, g3, g2, w3, g0, g2, g2, g1, g0, _, _],
        # Row 21: Front face of soundbox tapering cleanly downward (straight architectural edges)
        [_, _, _, _, _, g0, g3, g2, w3, g0, g2, g1, g1, g0, _, _],
        # Row 22: Lower front face of soundbox with honey trim accent at bottom edge
        [_, _, _, _, _, g0, g2, g2, w2, g2, g1, g1, g0, _, _, _],
        # Row 23: Soundbox bottom border resting in a carved honey-wood cradle/collar
        [_, _, _, _, _, w0, g0, g0, g0, g0, g0, w2, w0, _, _, _],
        # Row 24: Narrow wooden knee pedestal stem separating soundbox from the elliptical foot
        [_, _, _, _, _, w0, w4, w5, w4, w3, w2, w1, w0, _, _, _],
        # Row 25: Back rim of the elliptical wooden foot (widens out to x=3..12)
        [_, _, _, w0, w0, w0, w4, w4, w3, w2, w0, w0, w0, _, _, _],
        # Row 26: Upper 3/4 top surface of the elliptical wooden foot (widens to x=2..13, bright top-left highlight)
        [_, _, w0, w5, w5, w5, w4, w4, w4, w3, w3, w2, w2, w0, _, _],
        # Row 27: Lower 3/4 top surface of the elliptical wooden foot (full ellipse width x=2..13)
        [_, _, w0, w4, w5, w4, w4, w3, w3, w3, w2, w2, w1, w0, _, _],
        # Row 28: Front vertical side face of the elliptical wooden foot showing thickness & 3D volume
        [_, _, s0, w0, w3, w3, w2, w2, w2, w1, w1, w1, w0, s0, _, _],
        # Row 29: Curved bottom contour of the elliptical foot + soft ground shadow on flanks
        [_, _, _, s0, w0, w0, w1, w1, w1, w0, w0, w0, s0, _, _, _],
        # Row 30: Opaque contact shadow beneath the elliptical wooden foot
        [_, _, _, _, s1, s0, s0, s0, s0, s0, s0, s1, _, _, _, _],
        # Row 31: 1px bottom margin
        [_, _, _, _, _, _, _, _, _, _, _, _, _, _, _, _],
    ]

    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not None:
                img.putpixel((x, y), col)

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.size != expected_size:
        raise ValueError(
            f"{sprite_id}: Invalid size {img.size}, expected {expected_size}"
        )
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: Mode must be RGBA, got {img.mode}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: Non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: Unauthorized color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-willow-knee-harp": (draw_willow_knee_harp(), (16, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()