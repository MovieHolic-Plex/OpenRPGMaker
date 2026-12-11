import sys
import os
import math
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def validate_sprite(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: illegal color {(r,g,b)} at ({x},{y})")


def draw_ash_hoop(img, cx, cy, rx_out, ry_out, band_w, thickness_x, shade_bias=0):
    """
    Draws an upright broad ashwood mast hoop in 3/4 view.
    Ashwood uses cream + cedar ramps so the hoops look pale, steamed ashwood with bent-wood joints.
    The hoop stands upright tilted slightly so we see both its broad outer band thickness and open center.
    """
    ash = [
        PAL["cedar"][0],   # 0 darkest outline (#3b2634)
        PAL["cedar"][2],   # 1 deep shadow (#7a543e)
        PAL["cream"][2],   # 2 mid-dark ash (#ab9a78)
        PAL["cream"][3],   # 3 mid ash (#cdbd92)
        PAL["cream"][4],   # 4 lit ash (#e4d6a8)
        PAL["cream"][5],   # 5 highlight (#f2e8c4)
        PAL["cream"][6],   # 6 bright rim (#faf3dc)
    ]

    rx_in = rx_out - band_w
    ry_in = ry_out - band_w

    w, h = img.size
    mask = {}

    # Extrude slightly in +x/+y (broad bent-ash strap depth in 3/4 view)
    for step in range(thickness_x, -1, -1):
        ox = cx + step
        oy = cy + (step // 2)
        is_back_layer = (step > 0)
        for y in range(max(0, int(oy - ry_out - 2)), min(h, int(oy + ry_out + 3))):
            for x in range(max(0, int(ox - rx_out - 2)), min(w, int(ox + rx_out + 3))):
                dx_o = (x - ox) / rx_out
                dy_o = (y - oy) / ry_out
                d_out = dx_o * dx_o + dy_o * dy_o
                dx_i = (x - ox) / rx_in
                dy_i = (y - oy) / ry_in
                d_in = dx_i * dx_i + dy_i * dy_i

                if d_out <= 1.0 and d_in >= 1.0:
                    # Determine surface normal / lighting
                    angle = math.atan2(y - oy, x - ox)  # -pi..pi, top-left is ~ -2.35 rad
                    light = -math.cos(angle + 0.75)     # +1 at top-left, -1 at bottom-right
                    if is_back_layer:
                        # Side broad strap face of the ashwood hoop
                        idx = 2 if light < 0.2 else 3
                        if step == thickness_x:
                            idx = 1
                    else:
                        # Front face of hoop ring
                        if light > 0.55:
                            idx = 5
                        elif light > 0.15:
                            idx = 4
                        elif light > -0.35:
                            idx = 3
                        else:
                            idx = 2
                    idx = max(1, min(6, idx - shade_bias))
                    mask[(x, y)] = idx

    # Outline pass using ash[0] on boundary pixels, plus subtle top-left inner/outer specular
    final_px = {}
    for (x, y), idx in mask.items():
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_edge = any(n not in mask for n in neighbors)
        if is_edge:
            final_px[(x, y)] = ash[0]
        else:
            final_px[(x, y)] = ash[idx]

    for (x, y), col in final_px.items():
        put_px(img, x, y, col)

    # Top-left bright ash highlight along the upper arch & copper/raw-lashing rivet detail
    for dx in range(-3, 3):
        hx = int(cx + dx - 1)
        hy = int(cy - ry_out + 1)
        if (hx, hy) in mask and final_px.get((hx, hy)) != ash[0]:
            put_px(img, hx, hy, ash[6])

    # Small copper rivet fastening the bent ashwood scarf joint on the right side
    rx_rivet = int(cx + rx_out - 2)
    ry_rivet = int(cy - 1)
    if (rx_rivet, ry_rivet) in mask:
        put_px(img, rx_rivet, ry_rivet, PAL["orange"][2])
        if (rx_rivet, ry_rivet - 1) in mask:
            put_px(img, rx_rivet, ry_rivet - 1, PAL["orange"][4])


def make_mast_hoop_basket():
    """
    fa-harbor-mast-hoop-basket: 32x48 px.
    Three broad ashwood mast hoops stand upright in a low blue carrier,
    their overlapping open centers visible above its notched front board.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    blue = PAL["blue"]
    tile = PAL["tile"]
    wood = PAL["wood"]
    pave = PAL["pavement"]
    steel = PAL["steel"]

    # 1. Ground contact shadow at bottom (y=42..46)
    fill_ellipse(img, 16, 44, 13, 2.6, pave[0])
    fill_ellipse(img, 15.5, 43.5, 11, 1.8, PAL["ink"][0])

    # 2. Low blue carrier back wall & interior floor (3/4 top-down box: y=22..44, x=3..28)
    # Back inner rim & interior dark cavity before hoops sit inside
    fill_rect(img, 4, 23, 27, 32, blue[0])
    # Top rim of back board (y=22..24)
    fill_rect(img, 4, 22, 27, 23, blue[4])
    fill_rect(img, 4, 21, 27, 21, blue[0])  # back top outline
    fill_rect(img, 5, 22, 26, 22, blue[5])  # top-left lit bevel on back board
    # Interior back wall planks & shadow
    fill_rect(img, 5, 24, 26, 33, blue[1])
    for y_plank in (27, 30):
        fill_rect(img, 5, y_plank, 26, y_plank, blue[0])
    # Interior wooden bottom slats visible deep inside
    fill_rect(img, 6, 31, 25, 35, wood[1])

    # Left & right side walls receding in 3/4 view (top edges slope from y=22 down to front y=29)
    # Left side wall top plane (x=3..5, y=22..30)
    for i in range(8):
        y_top = 22 + i
        fill_rect(img, 3, y_top, 5, y_top + 13, blue[3])
        put_px(img, 3, y_top, blue[0])
        put_px(img, 4, y_top, blue[5])
        put_px(img, 5, y_top, blue[0])

    # Right side wall top plane & darker shaded outer right face (x=26..28)
    for i in range(8):
        y_top = 22 + i
        fill_rect(img, 26, y_top, 28, y_top + 13, blue[1])
        put_px(img, 26, y_top, blue[0])
        put_px(img, 27, y_top, blue[3])
        put_px(img, 28, y_top, blue[0])

    # 3. Three broad upright ashwood mast hoops arranged back-to-front so open centers overlap clearly!
    # Hoop 1 (Rear-left, tallest/highest y center so it peeks behind & left)
    draw_ash_hoop(img, cx=11.5, cy=15.0, rx_out=8.2, ry_out=11.5, band_w=3.1, thickness_x=2, shade_bias=1)

    # Hoop 2 (Middle-right, overlapping center of Hoop 1, open center clearly visible)
    draw_ash_hoop(img, cx=18.5, cy=18.0, rx_out=8.4, ry_out=11.5, band_w=3.1, thickness_x=2, shade_bias=0)

    # Hoop 3 (Front-center-left, sitting closest to notched front board, open center overlapping both!)
    draw_ash_hoop(img, cx=13.5, cy=21.5, rx_out=8.5, ry_out=11.5, band_w=3.2, thickness_x=2, shade_bias=0)

    # 4. Low Blue Carrier Front Wall with distinct U-NOTCHED front board (y=29..43, x=3..28)
    # Notch dips down in the center (x=10..21 dips from y=29 down to y=33) so overlapping open centers show above it!
    for x in range(3, 29):
        # Compute top y of notched front board at column x
        if x in (3, 28):
            y_rim = 29
        elif 10 <= x <= 21:
            # Stepped carpenter's notch in center of front board
            if x in (10, 21):
                y_rim = 30
            elif x in (11, 20):
                y_rim = 31
            elif x in (12, 19):
                y_rim = 32
            else:
                y_rim = 33
        else:
            y_rim = 29

        y_bot = 43 if 4 <= x <= 27 else 42

        for y in range(y_rim, y_bot + 1):
            if x == 3 or x == 28 or y == y_bot:
                put_px(img, x, y, blue[0])
            elif y == y_rim:
                put_px(img, x, y, blue[0])
            elif y == y_rim + 1:
                # Top thickness bevel of the front board & notch lip catching top-left light
                if x < 22:
                    put_px(img, x, y, blue[5] if x < 16 else blue[4])
                else:
                    put_px(img, x, y, blue[3])
            else:
                # Front face blue painted planks, lit on left, shaded toward right & bottom
                base = blue[3] if x < 18 else blue[2]
                if x >= 24 or y >= 41:
                    base = blue[1]
                if x in (5, 6, 7) and y < 38:
                    base = blue[4]
                # Horizontal plank seam at y=37
                if y == 37:
                    base = blue[1] if x < 20 else blue[0]
                elif y == 38 and x < 20:
                    base = blue[4]
                put_px(img, x, y, base)

    # Corner iron/steel brackets & rope handle detail on low blue carrier
    for y_br in (31, 32, 40, 41):
        put_px(img, 4, y_br, steel[1])
        put_px(img, 5, y_br, steel[4])
        put_px(img, 26, y_br, steel[2])
        put_px(img, 27, y_br, steel[0])

    # Small brass/iron carrier nameplate or cleat below the notch (x=14..17, y=39..40)
    fill_rect(img, 14, 39, 17, 40, wood[2])
    put_px(img, 14, 39, PAL["cedar"][5])
    put_px(img, 17, 40, wood[0])

    # Crisp outline check along left/right outer posts of carrier
    for y in range(22, 43):
        put_px(img, 3, y, blue[0])
        put_px(img, 28, y, blue[0])

    return img


def make_sea_salt_loaf():
    """
    fa-harbor-sea-salt-loaf: 16x16 px.
    A single squat golden shipboard loaf has a deep cross cut across its domed top
    and a pale crust of coarse salt along its near edge.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    # Material ramps
    crust_dark = PAL["wood"][0]       # #1e1420 darkest outline
    crust_shd1 = PAL["floorwood"][1]  # #5c3020 deep baked underside
    crust_shd2 = PAL["floorwood"][2]  # #804818 rich brown lower crust
    crust_mid = PAL["rooftile"][4]    # #c67832 golden-amber crust
    crust_lit = PAL["orange"][4]      # #e8a448 bright golden dome
    crust_hi = PAL["yellow"][4]       # #ecd060 top-left golden sheen

    crumb_deep = PAL["floorwood"][2]  # deep cut shadow inside cross score
    crumb_mid = PAL["cream"][3]       # toasted inner crumb
    crumb_lit = PAL["cream"][5]       # pale warm inner crumb lip
    crumb_hi = PAL["cream"][6]        # bright split dough edge

    salt_hi = PAL["white"][6]         # #fcfaf4 sparkling coarse sea salt crystal
    salt_mid = PAL["coolwhite"][4]    # #dde2e8 pale salt crystal
    salt_shd = PAL["coolwhite"][2]    # #a4acbe shaded salt crystal

    # 1. Soft opaque contact shadow under the squat loaf (y=13..14)
    for x in range(3, 14):
        put_px(img, x, 14, PAL["pavement"][0])
    put_px(img, 2, 13, PAL["pavement"][0])
    put_px(img, 14, 13, PAL["pavement"][0])

    # 2. Loaf silhouette (x=1..14, y=2..13) — squat 3/4 oval boule:
    # Top dome fills y=2..9 (~60% dome/top view), squat front crust face y=9..13
    loaf_pixels = set()
    cx, cy = 7.5, 8.0
    for y in range(2, 14):
        for x in range(1, 15):
            # Slightly flatter bottom, plump domed top
            ry = 5.8 if y < 8 else 5.2
            rx = 6.8
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                loaf_pixels.add((x, y))

    # Shade golden baked loaf volume (top-left light, darker lower-right front face)
    for (x, y) in loaf_pixels:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(n not in loaf_pixels for n in neighbors):
            put_px(img, x, y, crust_dark)
        else:
            # 3/4 lighting calculation
            lx = (x - 5.0) / 6.0
            ly = (y - 4.5) / 5.5
            d = math.sqrt(lx * lx + ly * ly)
            if y >= 11 or (x >= 11 and y >= 9):
                col = crust_shd1 if (y == 12 or x == 13) else crust_shd2
            elif y == 10 and x >= 8:
                col = crust_shd2
            elif d < 0.48:
                col = crust_hi
            elif d < 0.92 and y <= 8:
                col = crust_lit
            elif y <= 9 and x <= 10:
                col = crust_mid
            else:
                col = crust_shd2
            put_px(img, x, y, col)

    # 3. Deep baker's CROSS CUT across the domed top (centered around (7.5, 5.5) in 3/4 perspective)
    # Arm A: top-left to bottom-right diagonal score across dome
    arm_a = [(4, 4), (5, 4), (6, 5), (7, 5), (8, 6), (9, 6), (10, 7), (11, 7)]
    # Arm B: bottom-left to top-right diagonal score across dome
    arm_b = [(4, 7), (5, 7), (6, 6), (7, 6), (8, 5), (9, 5), (10, 4)]

    # First draw toasted split-crust dark crevice, then pale risen crumb edges catching light
    for (sx, sy) in arm_a + arm_b:
        if (sx, sy) in loaf_pixels:
            put_px(img, sx, sy, crumb_deep)
            # Expanded pale dough interior visible on the lit side of the deep slash
            if (sx, sy + 1) in loaf_pixels and sy + 1 <= 8:
                put_px(img, sx, sy + 1, crumb_lit)

    # Highlight the central burst of the cross cut so it reads unmistakably at 1x
    put_px(img, 7, 5, crumb_deep)
    put_px(img, 8, 5, crumb_deep)
    put_px(img, 7, 6, crumb_hi)
    put_px(img, 8, 6, crumb_lit)
    put_px(img, 6, 5, crumb_mid)
    put_px(img, 9, 6, crumb_mid)
    put_px(img, 5, 6, crumb_lit)
    put_px(img, 10, 5, crumb_mid)

    # 4. Pale crust of coarse sea salt clustered along its near (front/lower) edge (y=9..12, x=3..12)
    # Distinct chunky 1px & 2px crystalline flecks + crusted frosted band along the near rim
    salt_clusters = [
        (3, 10, salt_mid),
        (4, 10, salt_hi), (5, 10, salt_mid),
        (5, 11, salt_hi), (6, 11, salt_hi), (7, 10, salt_hi),
        (7, 11, salt_mid), (8, 11, salt_hi), (9, 11, salt_hi),
        (10, 10, salt_mid), (10, 11, salt_shd), (11, 10, salt_hi),
        (12, 9, salt_shd), (4, 11, salt_shd), (9, 12, salt_shd), (6, 12, salt_mid)
    ]
    for sx, sy, scol in salt_clusters:
        if (sx, sy) in loaf_pixels:
            put_px(img, sx, sy, scol)

    # Re-enforce clean bottom dark outline so salt sits strictly on the near front crust above outline
    for (x, y) in loaf_pixels:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(n not in loaf_pixels for n in neighbors):
            put_px(img, x, y, crust_dark)

    return img


def draw_storm_lantern(img, cx, base_y):
    """
    Draws one squat amber storm lantern centered horizontally at cx, sitting down inside the crate.
    Features:
    - Broad tiered copper cap & vent dome rising clearly above the crate top
    - Brass/copper wire bail / top ring
    - Squat glowing amber glass globe with protective dark wire guard ribs
    - Copper font / oil base nestled inside the padded crate
    """
    # Copper ramp (brick + orange + cedar warm metallic copper tones)
    cop_out = PAL["brick"][0]     # #2e1830 darkest copper outline
    cop_shd = PAL["brick"][2]     # #6b2c2b deep copper shadow
    cop_mid = PAL["brick"][4]     # #a8503e rich mid copper
    cop_lit = PAL["brick"][5]     # #c47452 lit copper
    cop_hi = PAL["aka"][6]        # #e0a070 specular copper highlight

    # Amber storm glass ramp (yellow + orange glowing warm flame core)
    amb_out = PAL["orange"][0]    # #4a2028 dark amber frame outline
    amb_shd = PAL["orange"][2]    # #a85420 deep amber edge
    amb_mid = PAL["orange"][3]    # #d07a2c rich amber glass
    amb_lit = PAL["yellow"][4]    # #ecd060 bright amber glow
    amb_core = PAL["yellow"][5]   # #f8eca0 hot wick center

    # 1. Top brass/copper ring handle above cap (y = base_y - 21 .. base_y - 19)
    top_y = base_y - 20
    for dx in range(-2, 3):
        put_px(img, cx + dx, top_y - 1, cop_out)
    put_px(img, cx - 2, top_y, cop_out)
    put_px(img, cx + 2, top_y, cop_out)
    put_px(img, cx - 1, top_y - 1, cop_lit)
    put_px(img, cx, top_y - 1, cop_hi)

    # 2. Copper Chimney Vent Neck (y = top_y .. top_y + 2, width 7)
    for y in range(top_y, top_y + 3):
        for dx in range(-3, 4):
            x = cx + dx
            if dx in (-3, 3) or y == top_y:
                col = cop_out
            elif dx == -2:
                col = cop_hi
            elif dx in (-1, 0):
                col = cop_lit
            elif dx == 1:
                col = cop_mid
            else:
                col = cop_shd
            put_px(img, x, y, col)
    # Vent holes on neck
    put_px(img, cx - 1, top_y + 1, cop_out)
    put_px(img, cx + 1, top_y + 1, cop_out)

    # 3. Broad Squat Copper Cap Hood (3/4 domed brim, y = top_y + 2 .. top_y + 7, width up to 15)
    cap_specs = [
        (top_y + 2, 4),
        (top_y + 3, 6),
        (top_y + 4, 7),
        (top_y + 5, 7),
        (top_y + 6, 6),
    ]
    for idx_row, (y, half_w) in enumerate(cap_specs):
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if abs(dx) == half_w or (idx_row == 0 and abs(dx) >= 3) or (idx_row == 4):
                col = cop_out
            else:
                # 3/4 top-left metallic copper sheen on domed hood
                if idx_row == 1:
                    col = cop_hi if dx < 0 else (cop_lit if dx <= 2 else cop_mid)
                elif idx_row == 2:
                    if dx <= -3:
                        col = cop_lit
                    elif dx <= -1:
                        col = cop_hi
                    elif dx <= 2:
                        col = cop_lit
                    elif dx <= 4:
                        col = cop_mid
                    else:
                        col = cop_shd
                else:  # idx_row == 3 (brim lip)
                    if dx <= -2:
                        col = cop_lit
                    elif dx <= 1:
                        col = cop_mid
                    else:
                        col = cop_shd
            put_px(img, x, y, col)

    # 4. Squat Bulging Amber Glass Globe (y = top_y + 7 .. top_y + 15)
    globe_rows = [
        (top_y + 7, 5),
        (top_y + 8, 6),
        (top_y + 9, 6),
        (top_y + 10, 6),
        (top_y + 11, 6),
        (top_y + 12, 6),
        (top_y + 13, 5),
    ]
    for r_i, (y, half_w) in enumerate(globe_rows):
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if abs(dx) == half_w:
                put_px(img, x, y, amb_out)
            else:
                # Distance from glowing flame center at (cx - 0.5, top_y + 10)
                dist = math.hypot(dx + 0.5, (y - (top_y + 10.0)) * 1.1)
                if dist < 1.6:
                    col = amb_core
                elif dist < 3.1:
                    col = amb_lit
                elif dist < 4.6:
                    col = amb_mid
                else:
                    col = amb_shd
                put_px(img, x, y, col)

    # Side storm-guard struts & thin protective wire cage bar across the amber globe
    for y in range(top_y + 7, top_y + 14):
        put_px(img, cx - 7, y, cop_out if y in (top_y + 7, top_y + 13) else cop_mid)
        put_px(img, cx + 7, y, cop_out)
    # Horizontal wire guard across middle of squat amber globe
    for dx in range(-5, 6):
        put_px(img, cx + dx, top_y + 10, cop_shd if dx > 0 else cop_mid)
    put_px(img, cx - 1, top_y + 9, amb_core)
    put_px(img, cx, top_y + 9, amb_core)
    put_px(img, cx - 2, top_y + 8, PAL["white"][6])  # tiny glass glint

    # 5. Squat Copper Oil Font Base (y = top_y + 14 .. base_y)
    for y in range(top_y + 14, base_y + 1):
        half_w = 6
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if abs(dx) == half_w or y == top_y + 14 or y == base_y:
                col = cop_out
            elif dx <= -2:
                col = cop_lit
            elif dx <= 1:
                col = cop_mid
            else:
                col = cop_shd
            put_px(img, x, y, col)


def make_lantern_cradle():
    """
    fa-harbor-lantern-cradle: 48x32 px.
    Two squat amber storm lanterns nest side by side in an open blue crate,
    their copper caps rising above a low cutaway front.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    pave = PAL["pavement"]

    # 1. Contact shadow beneath wide crate (x=3..44, y=28..30)
    fill_rect(img, 5, 29, 42, 30, pave[0])
    fill_rect(img, 3, 28, 44, 29, PAL["ink"][0])

    # 2. Open Blue Crate Back & Side Interior (3/4 top-down view)
    # Crate footprint: x=3..44, back top rim at y=9, front top rim at y=16 (cutaway dips to y=21), bottom at y=28
    # Back wall exterior/top plank rim (y=9..11, x=5..42)
    fill_rect(img, 5, 8, 42, 8, blue[0])     # back top outline
    fill_rect(img, 5, 9, 42, 9, blue[5])     # lit top plane of back plank
    fill_rect(img, 5, 10, 42, 10, blue[3])   # inner bevel of back plank
    fill_rect(img, 5, 11, 42, 22, blue[1])   # deep blue interior back wall
    fill_rect(img, 6, 14, 41, 14, blue[0])   # interior plank seam

    # Center wooden divider partition inside cradle separating the two lanterns (x=23..24, y=10..23)
    fill_rect(img, 23, 10, 24, 23, blue[0])
    fill_rect(img, 23, 10, 23, 15, blue[4])  # top edge of center cradle divider

    # Straw / rope dunnage padding nestled inside both compartments (y=18..24)
    for cx_pad in (14, 33):
        for dx in range(-7, 8):
            put_px(img, cx_pad + dx, 19, straw[1])
            put_px(img, cx_pad + dx, 20, straw[3] if (dx % 2 == 0) else straw[2])
            put_px(img, cx_pad + dx, 21, straw[4] if (dx % 3 == 0) else straw[2])

    # Receding left & right side walls of the open blue crate (3/4 top planes sloping from y=9 down to y=16)
    for i in range(8):
        y_step = 9 + i
        # Left side wall (x=3..6): top plane catches top-left light
        fill_rect(img, 3, y_step, 6, y_step + 12, blue[3])
        put_px(img, 3, y_step - 1, blue[0])
        put_px(img, 4, y_step, blue[5])
        put_px(img, 5, y_step, blue[4])
        put_px(img, 6, y_step, blue[0])

        # Right side wall (x=41..44): shaded outer side, medium top plane
        fill_rect(img, 41, y_step, 44, y_step + 12, blue[1])
        put_px(img, 41, y_step, blue[0])
        put_px(img, 42, y_step, blue[4])
        put_px(img, 43, y_step, blue[3])
        put_px(img, 44, y_step - 1, blue[0])

    # 3. Two Squat Amber Storm Lanterns nested side by side (cx=14 and cx=33)
    # Their copper caps rise up to y=2..10 (well above the crate's back rim y=9 and cutaway front y=21!)
    draw_storm_lantern(img, cx=14, base_y=23)
    draw_storm_lantern(img, cx=33, base_y=23)

    # A few extra wisps of golden packing straw tucked right around the lantern bases inside the cutaway
    for sx, sy, sc in [
        (8, 20, straw[4]), (9, 21, straw[3]), (19, 20, straw[4]), (20, 21, straw[2]),
        (28, 20, straw[4]), (29, 21, straw[3]), (38, 20, straw[3]), (39, 21, straw[2]),
    ]:
        put_px(img, sx, sy, sc)

    # 4. Open Blue Crate Front Face with wide LOW CUTAWAY FRONT (x=3..44, y=16..28)
    # Side posts stand at y=16 (x=3..7 and x=40..44), while the cutaway front dips down to y=21 across x=10..37
    # (with a small central cradle post hump at x=23..24 up to y=19 to echo the twin-cradle divider!)
    for x in range(3, 45):
        if x <= 7 or x >= 40:
            y_rim = 16
        elif x in (8, 39):
            y_rim = 18
        elif x in (9, 38):
            y_rim = 20
        elif x in (23, 24):
            y_rim = 19  # subtle center cradle notch divider
        elif x in (22, 25):
            y_rim = 20
        else:
            y_rim = 21  # low cutaway front revealing both glowing amber globes!

        y_bot = 28 if 4 <= x <= 43 else 27

        for y in range(y_rim, y_bot + 1):
            if x in (3, 44) or y == y_bot or y == y_rim:
                put_px(img, x, y, blue[0])
            elif y == y_rim + 1:
                # Top thickness bevel of the cutaway front plank catching warm light from top-left + lanterns
                if x < 38:
                    put_px(img, x, y, blue[5] if x < 26 else blue[4])
                else:
                    put_px(img, x, y, blue[3])
            else:
                # Painted blue crate front boards
                if x < 16:
                    col = blue[3]
                elif x < 34:
                    col = blue[2]
                else:
                    col = blue[1]
                # Left corner highlight
                if 4 <= x <= 6 and y < 25:
                    col = blue[4]
                # Horizontal plank groove at y=24
                if y == 24:
                    col = blue[1] if x < 34 else blue[0]
                elif y == 25 and x < 30:
                    col = blue[3]
                put_px(img, x, y, col)

    # Warm subtle amber bounce light on the top bevel of the cutaway directly beneath each lantern
    for dx in (-2, -1, 0, 1, 2):
        put_px(img, 14 + dx, 22, PAL["tile"][5])
        put_px(img, 33 + dx, 22, PAL["tile"][4])

    # Sturdy iron/steel corner reinforcements & side rope-handle slots on the crate posts
    for y_b in (18, 19, 25, 26):
        put_px(img, 4, y_b, steel[1])
        put_px(img, 5, y_b, steel[4])
        put_px(img, 42, y_b, steel[2])
        put_px(img, 43, y_b, steel[0])

    # Clean vertical outer edge outlines for crate sides
    for y in range(9, 28):
        if img.getpixel((3, y))[3] == 255:
            put_px(img, 3, y, blue[0])
        if img.getpixel((44, y))[3] == 255:
            put_px(img, 44, y, blue[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-mast-hoop-basket": (make_mast_hoop_basket(), (32, 48)),
        "fa-harbor-sea-salt-loaf": (make_sea_salt_loaf(), (16, 16)),
        "fa-harbor-lantern-cradle": (make_lantern_cradle(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()