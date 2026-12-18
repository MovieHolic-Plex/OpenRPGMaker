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


ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def px(img, x, y, color_hex):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def rect(img, x0, y0, x1, y1, color_hex):
    rgba = hex_to_rgba(color_hex)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < img.width and 0 <= y < img.height:
                img.putpixel((x, y), rgba)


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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_ballot_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PALETTE["wood"]
    C = PALETTE["cedar"]
    DW = PALETTE["darkwood"]
    FW = PALETTE["floorwood"]
    ST = PALETTE["steel"]
    OR = PALETTE["orange"]
    WH = PALETTE["white"]
    CR = PALETTE["cream"]
    INK = PALETTE["ink"]
    ASP = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow under trestle stand and drum
    rect(img, 2, 29, 26, 29, ASP[0])
    rect(img, 3, 30, 7, 30, ASP[1])
    rect(img, 21, 30, 25, 30, ASP[1])
    rect(img, 8, 28, 20, 28, ASP[0])

    # 2. Stand bottom horizontal crossbar (leaves open air y=22..24 below rotating drum)
    rect(img, 5, 25, 23, 27, DW[0])
    rect(img, 6, 25, 22, 25, W[3])
    rect(img, 10, 25, 18, 25, W[2])  # Drum shadow on crossbar
    rect(img, 6, 26, 22, 26, W[2])
    rect(img, 10, 26, 18, 26, DW[3])

    # 3. Left A-frame stand leg & squat foot
    rect(img, 3, 14, 5, 20, W[0])
    for y in range(15, 21):
        px(img, 4, y, W[4])
        px(img, 5, y, W[2])
    rect(img, 2, 21, 5, 25, W[0])
    for y in range(21, 26):
        px(img, 3, y, W[4])
        px(img, 4, y, W[3])
    rect(img, 1, 26, 6, 28, W[0])
    rect(img, 2, 26, 4, 26, W[5])
    px(img, 5, 26, W[3])
    rect(img, 2, 27, 5, 27, W[3])
    # Left iron axle bearing cap
    rect(img, 3, 11, 5, 14, ST[0])
    px(img, 4, 12, ST[5])
    px(img, 4, 13, ST[3])
    px(img, 5, 12, ST[4])
    px(img, 5, 13, ST[2])

    # 4. Right A-frame stand leg & squat foot
    rect(img, 23, 14, 25, 20, W[0])
    for y in range(15, 21):
        px(img, 23, y, W[1])
        px(img, 24, y, W[3])
    rect(img, 23, 21, 26, 25, W[0])
    for y in range(21, 26):
        px(img, 24, y, W[3])
        px(img, 25, y, W[2])
    rect(img, 22, 26, 27, 28, W[0])
    rect(img, 23, 26, 25, 26, W[4])
    px(img, 26, 26, W[2])
    rect(img, 23, 27, 26, 27, W[2])
    # Right iron axle bearing cap
    rect(img, 23, 11, 25, 14, ST[0])
    px(img, 23, 12, ST[4])
    px(img, 23, 13, ST[2])
    px(img, 24, 12, ST[3])
    px(img, 24, 13, ST[2])

    # 5. Hexagonal slatted wooden lottery cage (x=6..22, y=3..21)
    # Top outline & back-top vertex slat (y=3..5)
    rect(img, 8, 3, 20, 3, W[0])
    rect(img, 7, 4, 21, 5, W[0])
    rect(img, 8, 4, 14, 4, C[5])
    rect(img, 15, 4, 20, 4, C[4])
    rect(img, 8, 5, 14, 5, C[4])
    rect(img, 15, 5, 20, 5, C[3])

    # Top plane facet (y=6..8) - slatted hollow interior + wide copper ballot slot plate
    rect(img, 7, 6, 21, 7, W[0])
    rect(img, 6, 8, 22, 8, W[0])
    for y in (6, 7):
        px(img, 8, y, C[5])
        px(img, 20, y, C[3])
    px(img, 7, 8, C[5])
    px(img, 8, 8, C[4])
    px(img, 20, 8, C[3])
    px(img, 21, 8, C[2])
    # Hollow top interior visible beside copper plate
    rect(img, 9, 6, 19, 8, INK[0])
    px(img, 9, 6, DW[1])
    px(img, 19, 6, DW[1])

    # Copper top ballot slot plate (x=10..18, y=5..8)
    rect(img, 10, 5, 18, 8, OR[0])
    rect(img, 11, 6, 15, 6, OR[5])
    rect(img, 16, 6, 17, 6, OR[4])
    px(img, 11, 7, OR[4])
    rect(img, 12, 7, 16, 7, INK[0])  # Wide dark slot
    px(img, 17, 7, OR[3])
    rect(img, 11, 8, 17, 8, OR[2])

    # Front-top hexagon corner slat (y=9..10, brightest lit wooden beam)
    rect(img, 6, 9, 22, 10, W[0])
    px(img, 7, 9, ST[5])
    px(img, 7, 10, ST[3])
    px(img, 21, 9, ST[4])
    px(img, 21, 10, ST[2])
    rect(img, 8, 9, 15, 9, C[6])
    rect(img, 16, 9, 20, 9, C[5])
    rect(img, 8, 10, 15, 10, C[4])
    rect(img, 16, 10, 20, 10, C[3])

    # Main front facet of hexagonal cage (y=11..15)
    rect(img, 6, 11, 22, 15, W[0])
    # Left & right wooden end-frames + steel axle hubs
    for y in range(11, 16):
        px(img, 7, y, C[5] if y < 14 else C[4])
        px(img, 21, y, C[3] if y < 14 else W[4])
    px(img, 7, 12, ST[4])
    px(img, 7, 13, ST[2])
    px(img, 21, 12, ST[3])
    px(img, 21, 13, ST[1])

    # Dark hollow cage cavity (y=11..15, x=8..20)
    rect(img, 8, 11, 20, 15, INK[0])
    for y in (11, 12, 14, 15):
        px(img, 8, y, DW[1])
        px(img, 20, y, DW[1])

    # Small white ballot tokens visible inside upper & middle slatted windows
    # Window 1 (y=11..12)
    px(img, 10, 11, WH[6])
    px(img, 11, 11, WH[5])
    px(img, 10, 12, WH[5])
    px(img, 11, 12, WH[3])

    px(img, 14, 12, CR[6])
    px(img, 15, 12, CR[4])

    px(img, 17, 11, WH[6])
    px(img, 18, 11, WH[4])
    px(img, 17, 12, WH[4])
    px(img, 18, 12, WH[3])

    # Intermediate horizontal wooden cage slat (y=13) passing in front of cavity
    rect(img, 8, 13, 14, 13, C[5])
    rect(img, 15, 13, 19, 13, C[4])
    px(img, 20, 13, W[4])

    # Window 2 (y=14..15) - tumbling & settled white ballot tokens
    px(img, 9, 14, WH[6])
    px(img, 10, 14, WH[5])
    px(img, 9, 15, WH[4])
    px(img, 10, 15, WH[3])

    px(img, 12, 14, CR[6])
    px(img, 13, 14, CR[5])
    px(img, 12, 15, CR[4])
    px(img, 13, 15, CR[3])

    px(img, 15, 14, WH[6])
    px(img, 16, 14, WH[4])
    px(img, 15, 15, WH[5])
    px(img, 16, 15, WH[3])

    px(img, 18, 15, WH[5])
    px(img, 19, 15, WH[3])

    # Lower-front hexagon corner slat (y=16..17)
    rect(img, 6, 16, 22, 16, W[0])
    rect(img, 7, 17, 21, 17, W[0])
    px(img, 7, 16, ST[3])
    px(img, 21, 16, ST[2])
    rect(img, 8, 16, 14, 16, C[4])
    rect(img, 15, 16, 20, 16, C[3])
    rect(img, 8, 17, 14, 17, W[4])
    rect(img, 15, 17, 20, 17, W[3])

    # Lower slanted facet slatted window (y=18..19) packed with ballot tokens
    rect(img, 7, 18, 21, 19, W[0])
    for y in (18, 19):
        px(img, 8, y, W[4])
        px(img, 20, y, W[2])
    rect(img, 9, 18, 19, 19, INK[0])

    px(img, 10, 18, WH[5])
    px(img, 11, 18, WH[4])
    px(img, 10, 19, WH[3])
    px(img, 11, 19, WH[2])

    px(img, 13, 18, CR[5])
    px(img, 14, 18, CR[4])
    px(img, 13, 19, CR[3])
    px(img, 14, 19, CR[2])

    px(img, 16, 18, WH[5])
    px(img, 17, 18, WH[3])
    px(img, 16, 19, WH[3])
    px(img, 17, 19, WH[2])

    # Bottom hexagon vertex slat (y=20..21)
    rect(img, 8, 20, 20, 21, W[0])
    rect(img, 9, 20, 14, 20, W[3])
    rect(img, 15, 20, 19, 20, W[2])

    # 6. Side Crank Handle on right end (x=25..30, y=5..14)
    # Axle & vertical crank arm
    rect(img, 25, 11, 27, 14, ST[0])
    px(img, 25, 12, ST[5])
    px(img, 25, 13, ST[3])
    px(img, 26, 12, ST[4])
    px(img, 26, 13, ST[2])

    rect(img, 25, 6, 27, 11, ST[0])
    for y in range(6, 12):
        px(img, 26, y, ST[5] if y < 9 else ST[4])

    # Turned wooden crank grip knob (x=27..30, y=5..8)
    rect(img, 27, 5, 30, 8, FW[0])
    px(img, 27, 6, FW[5])
    px(img, 28, 6, FW[5])
    px(img, 29, 6, FW[4])
    px(img, 27, 7, FW[4])
    px(img, 28, 7, FW[3])
    px(img, 29, 7, FW[2])

    return img


def draw_half_moon_pie(img, x0, y0):
    OR = PALETTE["orange"]
    YL = PALETTE["yellow"]
    CR = PALETTE["cream"]
    INK = PALETTE["ink"]

    # 4x6 D-shaped half-moon pie with straight folded left spine and scalloped crimped arc
    # Subtle contact shadow on dark baking sheet
    px(img, x0 + 2, y0 + 1, INK[0])
    px(img, x0 + 4, y0 + 3, INK[0])
    px(img, x0 + 3, y0 + 5, INK[0])
    px(img, x0 + 1, y0 + 6, INK[0])
    px(img, x0 + 2, y0 + 6, INK[0])

    # Row 0 (top crimp tip)
    px(img, x0 + 0, y0 + 0, OR[3])
    px(img, x0 + 1, y0 + 0, CR[6])  # Crimp tooth 1

    # Row 1
    px(img, x0 + 0, y0 + 1, YL[5])  # Highlight on plump fold
    px(img, x0 + 1, y0 + 1, YL[4])
    px(img, x0 + 2, y0 + 1, OR[2])  # Toasted crimp pleat

    # Row 2
    px(img, x0 + 0, y0 + 2, YL[5])
    px(img, x0 + 1, y0 + 2, OR[4])
    px(img, x0 + 2, y0 + 2, OR[3])
    px(img, x0 + 3, y0 + 2, CR[5])  # Crimp tooth 2

    # Row 3
    px(img, x0 + 0, y0 + 3, YL[4])
    px(img, x0 + 1, y0 + 3, OR[1])  # Baked steam slit
    px(img, x0 + 2, y0 + 3, OR[4])
    px(img, x0 + 3, y0 + 3, OR[2])  # Toasted crimp pleat

    # Row 4
    px(img, x0 + 0, y0 + 4, OR[4])
    px(img, x0 + 1, y0 + 4, OR[3])
    px(img, x0 + 2, y0 + 4, CR[5])  # Crimp tooth 3

    # Row 5 (bottom corner)
    px(img, x0 + 0, y0 + 5, OR[2])
    px(img, x0 + 1, y0 + 5, OR[2])


def draw_cart_wheel(img, x0, y0):
    ST = PALETTE["steel"]
    W = PALETTE["wood"]
    C = PALETTE["cedar"]
    ASP = PALETTE["asphalt"]

    # 8x8 iron-rimmed spoked wooden wheel
    spans = [(2, 5), (1, 6), (0, 7), (0, 7), (0, 7), (0, 7), (1, 6), (2, 5)]
    for dy, (sx, ex) in enumerate(spans):
        for dx in range(sx, ex + 1):
            px(img, x0 + dx, y0 + dy, ST[0])

    # Top-left iron tire highlight
    for dx in range(2, 5):
        px(img, x0 + dx, y0 + 0, ST[3])
    px(img, x0 + 1, y0 + 1, ST[3])
    px(img, x0 + 0, y0 + 2, ST[3])
    px(img, x0 + 0, y0 + 3, ST[2])

    # Inner wooden felloe ring
    inner_spans = [(2, 5), (1, 6), (1, 6), (1, 6), (1, 6), (2, 5)]
    for idx, (sx, ex) in enumerate(inner_spans):
        dy = idx + 1
        for dx in range(sx, ex + 1):
            shade = C[4] if (dx + dy < 7) else W[3]
            px(img, x0 + dx, y0 + dy, shade)

    # Dark gaps between spokes (4x4 interior dx=2..5, dy=2..5)
    rect(img, x0 + 2, y0 + 2, x0 + 5, y0 + 5, ASP[0])
    # Wooden spokes (+ cross)
    for d in (2, 5):
        px(img, x0 + 3, y0 + d, W[4])
        px(img, x0 + 4, y0 + d, W[3])
        px(img, x0 + d, y0 + 3, W[4])
        px(img, x0 + d, y0 + 4, W[3])

    # 2x2 center steel axle hub
    px(img, x0 + 3, y0 + 3, ST[5])
    px(img, x0 + 4, y0 + 3, ST[3])
    px(img, x0 + 3, y0 + 4, ST[3])
    px(img, x0 + 4, y0 + 4, ST[1])


def draw_pastry_crimper_cart():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PALETTE["wood"]
    C = PALETTE["cedar"]
    ST = PALETTE["steel"]
    MP = PALETTE["maple"]
    ASP = PALETTE["asphalt"]
    INK = PALETTE["ink"]

    # 1. Soft opaque contact shadow on ground (y=28..30)
    rect(img, 3, 29, 24, 29, ASP[0])
    rect(img, 4, 30, 10, 30, ASP[1])
    rect(img, 17, 30, 23, 30, ASP[1])
    rect(img, 11, 28, 15, 28, ASP[0])

    # Undercarriage shadow between wheels
    rect(img, 10, 23, 16, 24, W[0])
    rect(img, 11, 23, 15, 23, ASP[0])

    # 2. Push handles extending from right side of handcart in 3/4 view
    # Far/upper handle bar (x=26..29, y=6..8)
    rect(img, 26, 6, 29, 8, W[0])
    px(img, 26, 7, ST[3])
    px(img, 27, 7, W[5])
    px(img, 28, 7, W[6])
    # Near/lower handle bar (x=26..30, y=14..16)
    rect(img, 26, 14, 30, 16, W[0])
    px(img, 26, 15, ST[4])
    px(img, 27, 15, C[5])
    px(img, 28, 15, C[5])
    px(img, 29, 15, C[6])

    # 3. Handcart Top Plane (x=1..26, y=5..15 -> 11px tall top plane above 14px front+wheels)
    rect(img, 1, 5, 26, 15, W[0])
    # Exposed wooden cart deck surface (x=2..25, y=6..14)
    rect(img, 2, 6, 25, 14, C[4])
    rect(img, 2, 6, 25, 8, C[5])
    px(img, 2, 6, C[6])
    # Subtle horizontal deck plank seam on exposed right side
    rect(img, 20, 10, 25, 10, C[3])
    # Front wooden top-edge bevel highlight (y=15)
    rect(img, 2, 15, 17, 15, C[6])
    rect(img, 18, 15, 25, 15, C[5])

    # 4. Dark Iron Baking Tray on left/center of cart top (x=3..19, y=6..14)
    rect(img, 3, 6, 19, 14, ST[0])
    # Tray raised metal rim
    rect(img, 3, 6, 14, 6, ST[4])
    rect(img, 15, 6, 19, 6, ST[3])
    for y in range(7, 14):
        px(img, 3, y, ST[4] if y < 11 else ST[3])
        px(img, 19, y, ST[2])
    rect(img, 3, 14, 13, 14, ST[3])
    rect(img, 14, 14, 19, 14, ST[2])
    # Tray drop-shadow onto right wood deck
    for y in range(7, 15):
        px(img, 20, y, C[2])

    # Dark seasoned sheet-pan interior (x=4..18, y=7..13)
    rect(img, 4, 7, 18, 13, ASP[1])
    rect(img, 4, 7, 18, 7, INK[0])
    for y in range(7, 14):
        px(img, 4, y, INK[0])

    # 5. Three golden Half-Moon Pies with scalloped crimped edges inside tray
    draw_half_moon_pie(img, 5, 7)
    draw_half_moon_pie(img, 10, 7)
    draw_half_moon_pie(img, 15, 7)

    # 6. Pastry Crimping Wheel Tool lying beside tray on wooden deck (x=21..25, y=6..14)
    # Fluted toothed metal crimper wheel (x=21..25, y=6..10, center at (23, 8))
    # Wheel shadow on wood deck
    px(img, 24, 10, C[2])
    px(img, 25, 9, C[2])
    # Inner steel disk
    rect(img, 22, 7, 24, 9, ST[4])
    px(img, 22, 7, ST[6])
    px(img, 23, 7, ST[5])
    px(img, 22, 8, ST[5])
    px(img, 24, 9, ST[2])
    px(img, 23, 8, ST[0])  # Center axle rivet
    # Alternating bright fluted gear teeth & dark notches around wheel perimeter
    px(img, 22, 6, ST[6])  # Tooth
    px(img, 23, 6, ST[1])  # Notch
    px(img, 24, 6, ST[5])  # Tooth
    px(img, 21, 7, ST[6])  # Tooth
    px(img, 21, 8, ST[1])  # Notch
    px(img, 21, 9, ST[5])  # Tooth
    px(img, 25, 7, ST[4])  # Tooth
    px(img, 25, 8, ST[0])  # Notch
    px(img, 25, 9, ST[3])  # Tooth
    px(img, 22, 10, ST[3])  # Tooth
    px(img, 23, 10, ST[4])  # Fork bridge

    # Steel neck collar (y=11)
    px(img, 22, 11, ST[0])
    px(img, 23, 11, ST[5])
    px(img, 24, 11, ST[1])

    # Turned maple wood handle (y=12..14)
    for y in (12, 13):
        px(img, 22, y, MP[5])
        px(img, 23, y, MP[3])
        px(img, 24, y, MP[0])
    px(img, 22, 14, MP[1])
    px(img, 23, 14, MP[0])

    # 7. Handcart Front Side Box / Apron (x=1..26, y=16..22)
    rect(img, 1, 16, 26, 22, W[0])
    # Under-lip shadow crease
    rect(img, 2, 16, 25, 16, W[1])
    # Upper wooden side plank (y=17..18)
    rect(img, 4, 17, 15, 18, W[4])
    rect(img, 16, 17, 23, 18, W[3])
    rect(img, 4, 17, 12, 17, W[5])
    # Horizontal plank seam (y=19)
    rect(img, 4, 19, 23, 19, W[1])
    # Lower wooden side plank (y=20..21)
    rect(img, 4, 20, 15, 21, W[3])
    rect(img, 16, 20, 23, 21, W[2])

    # Iron corner reinforcement straps & rivets on front corners
    rect(img, 2, 16, 3, 21, ST[1])
    px(img, 2, 17, ST[3])
    px(img, 3, 17, ST[5])
    px(img, 2, 18, ST[2])
    px(img, 2, 20, ST[3])
    px(img, 3, 20, ST[4])

    rect(img, 24, 16, 25, 21, ST[1])
    px(img, 24, 17, ST[4])
    px(img, 25, 17, ST[2])
    px(img, 24, 20, ST[3])

    # 8. Two front spoked wooden wheels with iron tires (y=21..28)
    draw_cart_wheel(img, 3, 21)
    draw_cart_wheel(img, 16, 21)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-guild-ballot-drum": draw_ballot_drum(),
        "fa-dwarven-pastry-crimper-cart": draw_pastry_crimper_cart(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()