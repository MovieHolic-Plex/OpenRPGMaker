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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for ramp in PALETTE.values()
    for h in ramp
}


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_plundered_silver():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    # Palette shorthands for polished silver, deep shadows, and bright specular gleams
    sh = hex_to_rgba(PALETTE["ink"][0])        # #1a1226 contact shadow
    s0 = hex_to_rgba(PALETTE["steel"][0])      # #1c1c2c silver dark outline
    s1 = hex_to_rgba(PALETTE["steel"][1])      # #30303f deep core shadow
    s2 = hex_to_rgba(PALETTE["steel"][2])      # #484a58 dark bevel / shadow
    s3 = hex_to_rgba(PALETTE["steel"][3])      # #646874 mid-dark steel
    s4 = hex_to_rgba(PALETTE["steel"][4])      # #848a92 mid steel

    c0 = hex_to_rgba(PALETTE["coolwhite"][0])  # #5c6480 cool shadow silver
    c1 = hex_to_rgba(PALETTE["coolwhite"][1])  # #8088a0 cool mid silver
    c2 = hex_to_rgba(PALETTE["coolwhite"][2])  # #a4acbe light cool silver
    c3 = hex_to_rgba(PALETTE["coolwhite"][3])  # #c4cad6 bright silver
    c4 = hex_to_rgba(PALETTE["coolwhite"][4])  # #dde2e8 gleaming silver
    c5 = hex_to_rgba(PALETTE["coolwhite"][5])  # #eef2f2 intense silver highlight
    w6 = hex_to_rgba(PALETTE["white"][6])      # #fcfaf4 pure specular gleam

    def put(x, y, col):
        if 0 <= x < 32 and 0 <= y < 16 and col is not None:
            px[x, y] = col

    def hspan(y, x1, x2, col):
        for x in range(x1, x2 + 1):
            put(x, y, col)

    def put_row(y, x_start, cols):
        for i, col in enumerate(cols):
            if col is not None:
                put(x_start + i, y, col)

    # -------------------------------------------------------------------------
    # 1. BIG ROUND 3/4 SILVER SERVING PLATTER (x=1..30, y=5..15)
    #    Wide gleaming rim, recessed mirror well, 3D front face, contact shadow
    # -------------------------------------------------------------------------
    # y = 5: top outer outline arc
    hspan(5, 10, 21, s0)

    # y = 6: upper rim catching top-left light
    hspan(6, 6, 9, s0)
    put_row(6, 10, [w6, w6, c5, c5, c4, c4, c4, c3, c3, c3, c2, c2])
    hspan(6, 22, 25, s0)

    # y = 7: wide upper-left/right rim + top inner bevel crease
    hspan(7, 3, 5, s0)
    put_row(7, 6, [w6, w6, c5, c5])
    put_row(7, 10, [s2, s2, s2, s2, s2, s2, s2, c0, c0, c0, c0, s3])
    put_row(7, 22, [c3, c3, c2, c2])
    hspan(7, 26, 28, s0)

    # y = 8: left gleaming rim, dark top-left inner bevel, mirror well + diagonal sheen, right rim
    put(2, 8, s0)
    put_row(8, 3, [w6, w6, c5])
    hspan(8, 6, 9, s2)
    put_row(8, 10, [c1, c1, c2, c2, c4, c5, c3, c2, c1, c1, c1, c1])
    put_row(8, 22, [s3, c1, c1, c2])
    put_row(8, 26, [c3, c2, s4])
    put(29, 8, s0)

    # y = 9: widest center of round 3/4 platter (x=1..30)
    put(1, 9, s0)
    put_row(9, 2, [w6, c5, c4])
    put(5, 9, s2)
    put_row(9, 6, [c1, c1, c1, c2, c2, c2, c3, c4, c5, c4, c2, c2, c1, c1, c1, c1, c1, c2, c2, c2])
    put(26, 9, c3)
    put_row(9, 27, [c2, s4, s3])
    put(30, 9, s0)

    # y = 10: lower-mid platter well + diagonal mirror sheen + lit right inner bevel
    put(2, 10, s0)
    put_row(10, 3, [c5, c4])
    put(5, 10, s3)
    put_row(10, 6, [c1, c1, c2, c2, c2, c3, c4, c5, c4, c3, c2, c2, c1, c1, c1, c2, c2, c2, c2, c3])
    put(26, 10, c4)
    put_row(10, 27, [c2, s4])
    put(29, 10, s0)

    # y = 11: lower platter well transitioning to lit front-facing inner bevel
    put(3, 11, s0)
    put_row(11, 4, [c5, c4])
    put_row(11, 6, [c2, c2, c2, c2])
    put_row(11, 10, [c2, c3, c4, c4, c3, c2, c2, c2, c2, c2, c3, c3])
    put_row(11, 22, [c3, c4, c3, c3])
    put_row(11, 26, [c2, s4])
    put(28, 11, s0)

    # y = 12: gleaming front-left raised rim, lit front inner step, right rim + outer bevel thickness
    put_row(12, 3, [s0, s2, s2])
    put_row(12, 6, [c5, w6, c5, c4])
    put_row(12, 10, [c3, c3, c4, c4, c3, c3, c3, c3, c4, c4, c3, c3])
    put_row(12, 22, [c3, c2, c2, s4])
    put_row(12, 26, [s1, s1, s0])

    # y = 13: 3D side thickness on left/right, brilliant front raised silver rim across center
    put_row(13, 4, [sh, s0])
    put_row(13, 6, [s0, s2, s2, s2])
    put_row(13, 10, [w6, w6, c5, c5, c4, c4, c3, c3, c3, c2, c2, s4])
    put_row(13, 22, [s1, s1, s1, s0])
    put_row(13, 26, [s0, sh])

    # y = 14: 1px vertical front side face of the heavy silver platter + outer bottom outline
    put_row(14, 6, [sh, s0, s0, s0])
    put_row(14, 10, [s2, s2, s2, s2, s2, s2, s1, s1, s1, s1, s1, s1])
    put_row(14, 22, [s0, s0, s0, sh])

    # y = 15: bottom dark outline of front rim face + grounded contact shadow
    put_row(15, 8, [sh, sh])
    hspan(15, 10, 21, s0)
    put_row(15, 22, [sh, sh, sh])

    # Grounding cast shadows on the platter well (down-right from top-left light)
    put(12, 10, s2)
    put_row(11, 11, [s1, s2])
    put(21, 9, s1)
    put_row(10, 19, [s1, s2, s2])
    put(27, 11, s2)

    # -------------------------------------------------------------------------
    # 2. TWO SILVER GOBLETS STANDING ON RIGHT HALF OF PLATTER
    #    Open 3/4 oval mouth, bright specular bowl, slender stem, flared foot
    # -------------------------------------------------------------------------
    def draw_goblet(x0, y0):
        put_row(y0 + 0, x0, [None, s0, s0, s0, None])
        put_row(y0 + 1, x0, [s0, c4, s1, s2, s0])       # open 3/4 cup hollow
        put_row(y0 + 2, x0, [s0, w6, c5, c3, s0])       # gleaming front rim lip
        put_row(y0 + 3, x0, [s0, w6, c3, s3, s0])       # upper bowl specular
        put_row(y0 + 4, x0, [s0, c4, c2, s2, s0])       # lower tapered bowl
        put_row(y0 + 5, x0, [None, s0, c3, s0, None])   # bowl calyx knop
        put_row(y0 + 6, x0, [None, s0, c5, s0, None])   # slender bright stem
        put_row(y0 + 7, x0, [None, s0, c3, s0, None])   # lower stem
        put_row(y0 + 8, x0, [s0, w6, c4, s3, s0])       # flared 3/4 round foot
        put_row(y0 + 9, x0, [None, s0, s0, s0, None])   # curved bottom resting on platter

    # Goblet 1 (back-right, x=17..21, y=0..9)
    draw_goblet(17, 0)
    # Goblet 2 (staggered forward-right in 3/4 depth, x=23..27, y=2..11)
    draw_goblet(23, 2)

    # -------------------------------------------------------------------------
    # 3. SILVER TEAPOT STANDING ON LEFT HALF OF PLATTER (x=1..15, y=0..11)
    #    Finial knob, domed lid, curved spout, spherical gleaming belly, C-handle
    # -------------------------------------------------------------------------
    # Finial ball knob & domed lid
    put(8, 0, s0)
    put_row(1, 7, [s0, w6, s0])
    put(2, 2, s0)  # spout tip cap
    put_row(2, 6, [s0, w6, c5, c2, s0])

    # y = 3: upturned spout tip (x=1..3), sky gap (x=4), 3/4 lid seam (x=5..11), handle top outline
    put_row(3, 1, [s0, w6, s0])
    put_row(3, 5, [s0, c3, s2, s2, s1, s1, s0])
    put_row(3, 12, [s0, s0])

    # y = 4: curved spout neck, bright pot shoulder, gleaming handle top arch
    put_row(4, 1, [s0, c5, c4, s0])
    put_row(4, 5, [s0, c5, w6, c4, c2, s2, s0])
    put_row(4, 12, [c5, c3, s0])

    # y = 5: spout joining upper belly, 2x2 specular reflection on belly, open handle loop
    put_row(5, 2, [s0, c4, c3])
    put_row(5, 5, [c5, w6, w6, c4, c2, s3, s1, s0])
    put_row(5, 13, [s1, c3, s0])

    # y = 6: lower spout curve, wide bulbous belly, open handle loop hole (x=13)
    put_row(6, 3, [s0, s3])
    put_row(6, 5, [c4, w6, w6, c3, c1, s3, s1, s0])
    put_row(6, 13, [s1, c2, s0])

    # y = 7: belly mid-lower shading, lower handle return bar
    put_row(7, 4, [s0, c3, c5, c4, c2, s3, s2, s1, s0])
    put_row(7, 13, [s3, s0])

    # y = 8: lower rounded belly with subtle reflected sheen + handle bottom outline
    put_row(8, 4, [s0, c1, c3, c2, s3, s2, s2, s1, s0])
    put(13, 8, s0)

    # y = 9: tapered waist above pedestal foot
    put_row(9, 5, [s0, s3, c1, s3, s2, s1, s0])

    # y = 10: flared gleaming 3/4 silver pedestal foot
    put_row(10, 5, [s0, w6, c4, c2, s3, s1, s0])

    # y = 11: curved foot bottom resting squarely inside the platter well
    hspan(11, 6, 10, s0)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_plundered_silver()
    validate_image(sprite, (32, 16))
    out_path = os.path.join(out_dir, "fa-pirate-plundered-silver.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()