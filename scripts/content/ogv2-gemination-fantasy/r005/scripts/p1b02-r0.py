import sys
import os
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

VALID_RGBS = set()
RAMP = {}
for name, cols in PALETTE.items():
    RAMP[name] = [hex_to_rgba(c) for c in cols]
    for c in RAMP[name]:
        VALID_RGBS.add(c[:3])

def render_from_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        assert len(row) == w, f"Row {y} length {len(row)} != {w}"
        for x, ch in enumerate(row):
            if ch != '.':
                px[x, y] = cmap[ch]
    return img

def validate_and_save(img, out_dir, sprite_id, expected_size):
    assert img.size == expected_size, f"{sprite_id} size mismatch: {img.size} != {expected_size}"
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y}) in {sprite_id}")
            if (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y}) in {sprite_id}")
    img.save(os.path.join(out_dir, f"{sprite_id}.png"))

def make_leech_crock():
    # 16x16 squat ivory crock with two stubby ear handles, wide black water surface,
    # and a thick purple leech curled over the front rim.
    cmap = {
        'c': RAMP["cream"][0],  # ivory dark outline
        '1': RAMP["cream"][1],  # deep shadow
        '2': RAMP["cream"][2],  # mid-dark ivory
        '3': RAMP["cream"][3],  # mid ivory
        '4': RAMP["cream"][4],  # light ivory
        '5': RAMP["cream"][5],  # highlight ivory
        '6': RAMP["cream"][6],  # specular ivory
        'w': RAMP["kuro"][0],   # pitch black water
        'v': RAMP["kuro"][1],   # dark water ripple
        'u': RAMP["kuro"][3],   # water glint
        'l': RAMP["ink"][0],    # leech outline
        'p': RAMP["pink"][1],   # leech dark purple
        'P': RAMP["pink"][2],   # leech mid purple
        'q': RAMP["pink"][3],   # leech highlight
        's': RAMP["pavement"][0], # contact shadow
    }
    grid = [
        "................",
        "....cccccccc....",
        "...c55444322c...",
        "..c5wuvwwwww2c..",
        "..c4wwwwlpww1c..",
        ".cc4wvwwpPww1cc.",
        "c543433lpqll212c",
        "c42c654lPpl31c1c",
        "cc1c554lPpl21cc.",
        "...c443lql321c..",
        "...c443lll221c..",
        "...c333332211c..",
        "...c22222111cc..",
        "..ssc111111css..",
        "...ssccccccss...",
        "................",
    ]
    return render_from_grid(grid, cmap)

def make_wax_slab_stack():
    # 32x16 staggered stack of three golden beeswax slabs, broad honeycomb pits across top,
    # and a thick softened corner drooping down the front.
    cmap = {
        'o': RAMP["yellow"][0],  # beeswax dark outline (#4a3020)
        '1': RAMP["yellow"][1],  # deep amber pit / shadow (#7a5420)
        '2': RAMP["yellow"][2],  # mid-dark gold (#aa8024)
        '3': RAMP["yellow"][3],  # mid gold (#d4ac38)
        '4': RAMP["yellow"][4],  # bright golden top (#ecd060)
        '5': RAMP["yellow"][5],  # specular top edge (#f8eca0)
        'a': RAMP["orange"][2],  # rich warm honeycomb pit (#a85420)
        'b': RAMP["orange"][3],  # warm golden transition (#d07a2c)
        's': RAMP["pavement"][0], # contact shadow
    }
    grid = [
        "................................",
        "......oooooooooooooooooo........",
        ".....o5544a44a44a44a4433o.......",
        "....o544a44a44a44a44a4432o......",
        "...o5444a44a44a44a44a44332o.....",
        "..o555555554455555555444321o....",
        "..o333b33o432o33322222211124o...",
        "..o221a11o321o221111111oo2343o..",
        ".oo544oooooooo21o443332221122o..",
        ".o5433333o321o44333332222111o...",
        ".o3322221o211o2222221111111o....",
        ".oo111111o211oooooooooooooo.....",
        "..oooooooo44333333332222211o....",
        "..sso33332o21o222211111111oss...",
        "...ssoooooo11oooooooooooooss....",
        "..........sssooossssssssss......",
    ]
    return render_from_grid(grid, cmap)

def make_rock_tumbler():
    # 32x32 broad hexagonal iron drum resting sideways on two oak runners,
    # with a copper hatch across its upper facet and a square axle boss on its near end.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    st = RAMP["steel"]      # 0..6 iron drum & square axle boss
    cp = RAMP["rooftile"]   # 0..6 copper hatch
    wd = RAMP["wood"]       # 0..6 oak runners
    sh = RAMP["pavement"][0] # contact shadow

    def put(x, y, col):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    def rect(x0, y0, x1, y1, col):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                put(x, y, col)

    # 1. Contact shadow under the two oak runners and barrel base
    rect(2, 27, 29, 29, sh)
    rect(3, 30, 28, 30, sh)
    rect(4, 24, 27, 26, sh)

    # 2. Rear/Left and Front/Right Oak Runners (Cradle skids running under drum)
    # Left oak runner (x=2..9, y=22..29) & Right oak runner (x=21..28, y=22..29)
    for rx0, rx1 in [(2, 9), (21, 28)]:
        # Outline
        rect(rx0, 22, rx1, 29, wd[0])
        # Top chamfered surface of runner sticking out in front/back
        rect(rx0 + 1, 23, rx1 - 1, 24, wd[5])
        put(rx0 + 1, 23, wd[6])
        put(rx0 + 2, 23, wd[6])
        # Front vertical face of runner
        rect(rx0 + 1, 25, rx1 - 1, 27, wd[4])
        rect(rx0 + 1, 28, rx1 - 1, 28, wd[2])
        # Wood grain and iron bolt on runner front
        put(rx0 + 2, 26, wd[3])
        put(rx0 + 5, 26, wd[3])
        put(rx0 + 3, 24, st[2])  # mounting bolt
        # Wooden chock blocks angled up to cradle the hexagonal drum
        rect(rx0 + 1, 19, rx1 - 1, 22, wd[0])
        rect(rx0 + 2, 20, rx1 - 2, 21, wd[3])
        put(rx0 + 2, 20, wd[5])

    # Crossbeam connecting the two oak runners underneath (x=10..20, y=24..27)
    rect(10, 24, 20, 27, wd[0])
    rect(10, 25, 20, 25, wd[4])
    rect(10, 26, 20, 26, wd[2])

    # 3. Broad Hexagonal Iron Drum (sideways cylinder with 3 visible longitudinal facets
    # and a prominent hexagonal near-end cap on the left/front-left at x=3..11)
    # Drum spans x=3..28, y=4..23.
    # Let's draw the longitudinal body first (x=9..28), then the near hexagonal end face (x=3..11).

    # Top facet (y=4..10): angled upward toward top-left light
    for y in range(4, 11):
        shift = (10 - y) // 2  # slopes gently for hexagonal profile
        x_start = 8 + shift
        x_end = 26 + (shift // 2)
        for x in range(x_start, x_end + 1):
            if y == 4 or x == x_end:
                put(x, y, st[0])
            elif y == 5:
                put(x, y, st[5])
            elif y == 10:
                put(x, y, st[1])  # facet ridge seam
            else:
                put(x, y, st[4])

    # Middle front facet (y=11..17): vertical flat iron face
    for y in range(11, 18):
        x_start = 10
        x_end = 28
        for x in range(x_start, x_end + 1):
            if x == x_end:
                put(x, y, st[0])
            elif y == 11:
                put(x, y, st[5])  # bright lit edge below top seam
            elif y == 17:
                put(x, y, st[0])  # bottom facet ridge seam
            elif x > 25:
                put(x, y, st[2])  # right side curvature shadow
            else:
                put(x, y, st[3])

    # Bottom front facet (y=18..23): slopes inward toward bottom
    for y in range(18, 24):
        inset = (y - 17) // 2
        x_start = 9 + inset
        x_end = 28 - inset
        for x in range(x_start, x_end + 1):
            if y == 23 or x == x_end:
                put(x, y, st[0])
            elif y == 18:
                put(x, y, st[2])
            else:
                put(x, y, st[1])

    # Rivet bands along the iron drum body (at x=25)
    for ry in [6, 8, 12, 14, 16, 19, 21]:
        put(25, ry, st[1])
        put(24, ry, st[5])

    # 4. Copper Hatch across the upper facet (x=14..23, y=5..9)
    rect(13, 5, 23, 9, cp[0])       # dark copper outline
    rect(14, 6, 22, 8, cp[4])       # mid-bright copper plate
    rect(14, 6, 22, 6, cp[6])       # top highlight edge
    rect(14, 8, 22, 8, cp[3])       # lower shaded edge of hatch
    # Corner rivets & heavy latch handles on copper hatch
    put(14, 6, cp[5])
    put(22, 6, cp[5])
    put(16, 7, cp[2])
    put(20, 7, cp[2])
    # Raised copper hinges/clamps crossing the seam onto the middle facet
    rect(15, 9, 16, 11, cp[0])
    put(15, 9, cp[5])
    put(15, 10, cp[3])
    rect(20, 9, 21, 11, cp[0])
    put(20, 9, cp[5])
    put(20, 10, cp[3])

    # 5. Near-end Hexagonal Cap (x=3..11, y=5..22) in 3/4 view
    # Defines the unmistakable hexagonal cross-section of the sideways drum
    hex_rows = [
        (5,  6, 9),
        (6,  5, 10),
        (7,  5, 10),
        (8,  4, 11),
        (9,  4, 11),
        (10, 3, 12),
        (11, 3, 12),
        (12, 3, 12),
        (13, 3, 12),
        (14, 3, 12),
        (15, 3, 12),
        (16, 3, 12),
        (17, 3, 12),
        (18, 4, 11),
        (19, 4, 11),
        (20, 5, 10),
        (21, 5, 10),
        (22, 6, 9),
    ]
    for y, x0, x1 in hex_rows:
        for x in range(x0, x1 + 1):
            if y in (5, 22) or x in (x0, x1):
                put(x, y, st[0])
            elif y == 6 or x == x0 + 1:
                put(x, y, st[5])  # top-left rim highlight
            elif x == x1 - 1 or y == 21:
                put(x, y, st[1])  # inner rim shadow
            elif y < 11:
                put(x, y, st[4])
            elif y < 17:
                put(x, y, st[3])
            else:
                put(x, y, st[2])

    # Connect facet seams cleanly to the hexagonal cap's corners
    put(12, 10, st[5])
    put(12, 17, st[1])

    # 6. Square Axle Boss protruding from the center of the near hexagonal end (x=5..10, y=11..16)
    rect(5, 11, 10, 16, st[0])      # boss outline
    rect(6, 12, 9, 15, st[4])       # boss front face
    rect(6, 12, 9, 12, st[6])       # top highlight on square boss
    rect(6, 12, 6, 15, st[5])       # left highlight on square boss
    rect(7, 15, 9, 15, st[2])       # bottom shadow on square boss
    rect(9, 13, 9, 15, st[2])       # right shadow on square boss
    # Center iron axle pin inside the boss
    rect(7, 13, 8, 14, st[1])
    put(7, 13, st[5])

    # Small iron support bracket from left runner up to the axle boss
    rect(5, 17, 6, 22, st[0])
    for y in range(17, 22):
        put(5, y, st[3])

    return img

def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-leech-crock", make_leech_crock(), (16, 16)),
        ("fa-wax-slab-stack", make_wax_slab_stack(), (32, 16)),
        ("fa-rock-tumbler", make_rock_tumbler(), (32, 32)),
    ]

    for sprite_id, img, expected_size in sprites:
        validate_and_save(img, out_dir, sprite_id, expected_size)

if __name__ == "__main__":
    main()