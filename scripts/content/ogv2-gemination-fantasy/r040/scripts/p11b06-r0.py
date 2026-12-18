import sys
import os
import math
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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {c[:3] for cols in RAMP.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def validate_image(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: invalid mode or size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_cask_saddle():
    """
    fa-cellar-cask-saddle (32x32)
    Strict 3/4 top-down view of a horizontal wooden barrel lying sideways (left-to-right)
    on wooden chocks/stand, seen from the side showing horizontal curved staves and 4 vertical
    iron hoops (NO round circular end face / center bolt). A rich red leather saddle with a
    short curved cantle/backrest on the right and low pommel on the left straddles the top,
    cinched with a dark strap and brass buckle.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    wood = RAMP["wood"]
    dwood = RAMP["darkwood"]
    cedar = RAMP["cedar"]
    steel = RAMP["steel"]
    red = RAMP["red"]
    yel = RAMP["yellow"]

    # 1. Ground contact shadow (opaque dark ramp pixels)
    hline(img, 5, 27, 29, pave[0])
    hline(img, 3, 28, 28, ink[0])
    hline(img, 4, 27, 27, ink[0])
    px(img, 29, 28, pave[0])
    px(img, 4, 29, pave[0])

    # 2. Wooden Stand / Chocks (cradle legs on left and right, stretcher bar between)
    # Rear chock parts (sticking out slightly higher/behind barrel in 3/4 top-down)
    # Left chock rear & front blocks
    # Stretcher beam connecting left & right chocks underneath barrel
    rect(img, 7, 25, 24, 26, dwood[2])
    hline(img, 7, 24, 24, dwood[3])
    hline(img, 7, 24, 27, dwood[0])

    # Left chock leg (x=4..8, y=21..28)
    rect(img, 4, 22, 8, 27, dwood[3])
    hline(img, 4, 8, 21, dwood[4])  # top 3/4 bevel of chock leg
    vline(img, 4, 21, 27, dwood[0])  # left outline
    vline(img, 8, 22, 27, dwood[0])  # inner outline
    hline(img, 4, 8, 28, dwood[0])  # bottom outline
    vline(img, 5, 22, 27, dwood[4])  # left highlight
    vline(img, 7, 23, 27, dwood[1])  # right shade

    # Right chock leg (x=23..27, y=21..28)
    rect(img, 23, 22, 27, 27, dwood[2])
    hline(img, 23, 27, 21, dwood[3])
    vline(img, 23, 22, 27, dwood[0])
    vline(img, 27, 21, 27, dwood[0])
    hline(img, 23, 27, 28, dwood[0])
    vline(img, 24, 22, 27, dwood[3])
    vline(img, 26, 22, 27, dwood[1])

    # 3. Horizontal Wooden Barrel lying sideways (x=2..29, y=9..24)
    # Bilge bulges gently in middle (x=10..21 is 2px taller than ends x=3..5 and x=26..28)
    def barrel_bounds(x):
        # Distance from horizontal center 15.5
        dx = abs(x - 15.5)
        if dx <= 6.0:
            return 9, 24
        elif dx <= 10.0:
            return 10, 23
        else:
            return 11, 22

    # Fill barrel body with 3/4 top-down cylindrical stave shading + distinct stave seams
    for x in range(3, 29):
        y_top, y_bot = barrel_bounds(x)
        height = y_bot - y_top
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                px(img, x, y, wood[0])
                continue
            # Relative vertical position 0.0 (top plane) .. 1.0 (bottom)
            t = (y - y_top) / float(height)
            # Light from top-left: slight darkening towards right end (x > 22)
            right_shade = 1 if x >= 24 else (0 if x >= 7 else 0)
            if t < 0.22:
                # Top-facing plane of barrel
                shade_idx = 5 - right_shade
            elif t < 0.42:
                # Upper-front highlight ridge
                shade_idx = 6 - right_shade
            elif t < 0.65:
                # Mid-front face
                shade_idx = 4 - right_shade
            elif t < 0.84:
                # Lower front face
                shade_idx = 3 - (1 if x >= 23 else 0)
            else:
                # Under-curve core shadow
                shade_idx = 1
            shade_idx = max(1, min(6, shade_idx))
            px(img, x, y, wood[shade_idx])

        # Stave seam lines following barrel bilge curvature
        s1 = y_top + 3
        s2 = y_top + 7
        s3 = y_bot - 3
        if y_top < s1 < y_bot:
            px(img, x, s1, wood[3] if x < 23 else wood[2])
            if 7 <= x <= 20 and s1 + 1 < y_bot:
                px(img, x, s1 + 1, cedar[5])  # crisp top-left stave edge catchlight
        if y_top < s2 < y_bot:
            px(img, x, s2, wood[2])
        if y_top < s3 < y_bot:
            px(img, x, s3, wood[1])

    # Left and right curved side-profile chime rims (strictly side-view edges, NO flat end face)
    for y in range(11, 23):
        px(img, 2, y, wood[0])
        px(img, 3, y, wood[4] if y < 17 else wood[2])
        px(img, 29, y, wood[0])
        px(img, 28, y, wood[2] if y < 17 else wood[1])
    # Corner rounding cleanup
    px(img, 2, 11, (0, 0, 0, 0))
    px(img, 2, 22, (0, 0, 0, 0))
    px(img, 29, 11, (0, 0, 0, 0))
    px(img, 29, 22, (0, 0, 0, 0))
    px(img, 3, 11, wood[0])
    px(img, 3, 22, wood[0])
    px(img, 28, 11, wood[0])
    px(img, 28, 22, wood[0])

    # Small wooden spigot/tap on left chime edge (reinforces side-lying barrel silhouette)
    px(img, 1, 16, dwood[0])
    px(img, 2, 16, cedar[4])
    px(img, 1, 17, cedar[3])
    px(img, 1, 18, dwood[0])
    px(img, 2, 15, dwood[0])
    px(img, 1, 15, yel[3])  # tiny brass tap handle

    # 4. Vertical Iron Barrel Hoops (4 bands curving slightly vertically with perspective)
    hoop_xs = [5, 9, 22, 26]
    for hx in hoop_xs:
        y_top, y_bot = barrel_bounds(hx)
        for y in range(y_top, y_bot + 1):
            # Slight 1px curve outward away from center to show 3D cylinder wrap
            cx = hx - 1 if (hx < 15 and 13 <= y <= 20) else (hx + 1 if (hx > 15 and 13 <= y <= 20) else hx)
            if y == y_top or y == y_bot:
                px(img, cx, y, steel[0])
            else:
                t = (y - y_top) / float(y_bot - y_top)
                if t < 0.25:
                    col = steel[4]
                elif t < 0.48:
                    col = steel[5] if hx < 23 else steel[4]
                elif t < 0.75:
                    col = steel[3] if hx < 23 else steel[2]
                else:
                    col = steel[1]
                px(img, cx, y, col)
                # Dark edge line next to hoop for crispness
                edge_x = cx + 1 if hx < 15 else cx - 1
                if y_top < y < y_bot:
                    # Subtle rivet on mid-front
                    if y == y_top + 5:
                        px(img, cx, y, steel[6])
                    if y == y_top + 2 or y == y_bot - 2:
                        px(img, edge_x, y, steel[0])

    # 5. Girth / Cinch Leather Strap wrapping vertically around center of barrel (x=14..16)
    y_top_c, y_bot_c = barrel_bounds(15)
    for y in range(14, y_bot_c + 1):
        if y == y_bot_c:
            hline(img, 14, 16, y, dwood[0])
        else:
            px(img, 14, y, dwood[0])
            px(img, 15, y, dwood[4] if y < 20 else dwood[2])
            px(img, 16, y, dwood[0])

    # Brass cinch buckle on front face of barrel (x=14..16, y=18..20)
    rect(img, 14, 18, 16, 20, yel[2])
    px(img, 14, 18, yel[5])
    px(img, 15, 18, yel[4])
    px(img, 14, 19, yel[4])
    px(img, 15, 19, dwood[1])  # center tongue of buckle
    px(img, 16, 20, yel[0])

    # 6. Red Leather Saddle straddling top of barrel (x=9..23, y=3..18)
    # Features:
    # - Broad top seat plane clearly visible in 3/4 view (y=6..11)
    # - Raised pommel / swell at front-left (x=9..12, y=5..10)
    # - Short curved backrest / cantle rising on right (x=19..23, y=3..10)
    # - Rounded saddle skirt / flap draping down the front side of barrel (x=10..21, y=11..17)

    # Saddle Blanket / Under-pad peeking out 1px around skirt (warm cream/straw edge)
    straw = RAMP["straw"]
    for x in range(10, 22):
        flap_bot = 17 if 12 <= x <= 19 else (16 if 11 <= x <= 20 else 14)
        px(img, x, flap_bot + 1, straw[0])
        px(img, x, flap_bot, straw[3] if x < 18 else straw[2])

    # Main Red Leather Saddle Skirt (draping over front of barrel)
    for x in range(11, 21):
        flap_bot = 16 if 12 <= x <= 19 else 15
        for y in range(10, flap_bot + 1):
            if y == flap_bot or x == 11 or x == 20:
                px(img, x, y, red[0])
            else:
                if y <= 12:
                    col = red[3] if x < 18 else red[2]
                elif y <= 14:
                    col = red[2] if x < 17 else red[1]
                else:
                    col = red[1]
                px(img, x, y, col)
    # Decorative light leather stitching/highlight along skirt border
    hline(img, 13, 18, 15, red[3])
    px(img, 12, 14, red[4])
    px(img, 12, 13, red[4])

    # Saddle Seat Top Plane (3/4 view dipped seat, x=11..20, y=6..11)
    for x in range(11, 21):
        for y in range(7, 12):
            if y == 7:
                px(img, x, y, red[0])  # far top outline of seat
            elif y == 8:
                px(img, x, y, red[4] if x < 18 else red[3])  # bright top plane
            elif y == 9:
                px(img, x, y, red[3])  # seat hollow
            elif y == 10:
                px(img, x, y, red[4])  # near rim catchlight of seat
            elif y == 11:
                px(img, x, y, red[2])  # transition into skirt

    # Pommel / Front Swell on left of saddle (x=9..12, y=5..10)
    rect(img, 10, 6, 12, 9, red[3])
    hline(img, 10, 12, 5, red[0])
    vline(img, 9, 6, 9, red[0])
    px(img, 10, 10, red[0])
    px(img, 10, 6, red[5])  # top-left bright highlight on pommel
    px(img, 11, 6, red[4])
    px(img, 10, 7, red[4])
    px(img, 12, 8, red[2])

    # Short Curved Backrest / Cantle rising on right (x=18..23, y=3..10)
    # Shows curved 3/4 top rim, inner concave front-left face, and shaded outer right back
    # Outline
    hline(img, 19, 22, 3, red[0])
    px(img, 18, 4, red[0])
    px(img, 18, 5, red[0])
    px(img, 18, 6, red[0])
    vline(img, 23, 4, 9, red[0])
    px(img, 22, 10, red[0])
    px(img, 21, 11, red[0])

    # Cantle body fill
    # Top thickness rim (y=4)
    px(img, 19, 4, red[5])
    px(img, 20, 4, red[5])
    px(img, 21, 4, red[4])
    px(img, 22, 4, red[3])

    # Inner curved backrest face (facing top-left light) & right outer bevel
    for y in range(5, 10):
        px(img, 19, y, red[4] if y <= 7 else red[3])
        px(img, 20, y, red[3] if y <= 7 else red[2])
        px(img, 21, y, red[2])
        px(img, 22, y, red[1])
    px(img, 21, 10, red[1])

    # Brass studs on cantle & pommel
    px(img, 21, 6, yel[4])
    px(img, 11, 8, yel[4])

    # Stirrup leather & iron stirrup hanging down front skirt (x=15..17, y=12..21)
    vline(img, 15, 12, 17, red[0])
    vline(img, 16, 12, 17, red[2])
    # Small iron stirrup loop at bottom of strap
    hline(img, 14, 17, 20, steel[4])
    hline(img, 14, 17, 21, steel[0])
    px(img, 14, 19, steel[5])
    px(img, 17, 19, steel[2])
    px(img, 15, 18, steel[4])
    px(img, 16, 18, steel[3])

    return img


def draw_pickle_fork_caddy():
    """
    fa-pickle-fork-caddy (32x32)
    Strict 3/4 top-down view of a squat open blue-painted wooden tray/caddy with a central
    overhead wooden carry handle. Inside the open divided tray:
      - Left compartment: three long-tined wooden pickle forks angled upward and splayed
        naturally at varied angles (NOT symmetrical antennae).
      - Right compartment: a small clear glass jar packed with bright green pickles and a cork/wood lid.
      - Clean uninterrupted blue wooden front wall with subtle horizontal plank grain
        (NO windows, panels, bolts, or symmetrical face-like motifs).
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    blue = RAMP["blue"]
    tile = RAMP["tile"]
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    dwood = RAMP["darkwood"]
    glass = RAMP["glass"]
    fol = RAMP["foliage"]
    grn = RAMP["green"]
    cwhite = RAMP["coolwhite"]

    # 1. Ground contact shadow under tray (opaque dark shades)
    hline(img, 6, 27, 29, pave[0])
    hline(img, 5, 28, 28, ink[0])
    px(img, 4, 27, pave[0])
    px(img, 28, 27, pave[0])

    # 2. Rear Tray Wall & Open Tray Interior (x=5..26, y=14..21)
    # In 3/4 top-down view, the open top of the tray spans y=14..20, and the front wall spans y=20..27.
    # Back rim of blue wooden tray (y=14..15)
    hline(img, 6, 25, 14, blue[0])
    hline(img, 6, 25, 15, blue[4])  # top thickness of rear wall catching light
    # Inner back wall visible inside tray (y=16..19) - dark shaded blue-wood interior
    rect(img, 6, 16, 25, 19, blue[1])
    hline(img, 6, 25, 19, blue[0])  # deep interior shadow corner

    # Left and Right slanted/stepped side rims in 3/4 view (x=4..6 and x=25..27, y=15..20)
    # Left rim top plane (brightly lit from top-left)
    vline(img, 4, 16, 21, blue[0])
    px(img, 5, 15, blue[0])
    vline(img, 5, 16, 20, blue[5])  # top bevel of left wall
    vline(img, 6, 16, 19, blue[2])  # inner shadow edge

    # Right rim top plane (slightly less bright than left)
    vline(img, 27, 16, 21, blue[0])
    px(img, 26, 15, blue[0])
    vline(img, 26, 16, 20, blue[3])  # top bevel of right wall
    vline(img, 25, 16, 19, blue[1])

    # Central interior wooden divider (x=15..16, y=15..19) running front-to-back
    vline(img, 15, 15, 19, blue[3])
    vline(img, 16, 15, 19, blue[1])

    # 3. Back Post of Central Carry Handle (rises from center divider behind items)
    # Slight 3/4 perspective offset: back post at x=15..16, arching forward to front post or side-to-side?
    # Let's make an asymmetrical-depth 3/4 arch handle spanning front-to-back OR offset left-to-right bridge
    # Better yet: a classic caddy bridge handle attached to left & right side walls? NO! Wait:
    # Prompt says: "holds three broad two-pronged pickle forks with their tines splayed above its high central carrying loop.
    # Draw an open wooden tray with a carry handle holding several long-tined wooden forks and a small glass jar of green pickles; no windows or panels on the front.."
    # If the carry handle runs front-to-back along the central divider (x=14..17, arching up to y=6..15),
    # then forks sit on the LEFT side of the central handle (x=5..14) and the green pickle jar sits on the RIGHT side (x=17..25)!
    # That completely eliminates ANY bilateral face symmetry (forks on left, round green jar on right, wood handle loop in center)!

    # Let's draw the rear vertical leg & arch of the central front-to-back wooden carry handle first (so items in front overlap cleanly, or handle sits between left forks and right jar!)
    # Central wooden carry handle loop in 3/4 view:
    # Rear post at x=14..15, y=8..16; Top bar slanting slightly forward-right from (14,7) to (16,9); Front post at x=16..17, y=9..20!
    # Because it's viewed in 3/4 perspective, you see the open loop hole in the middle (x=15, y=10..15)!
    # Let's draw the rear post of the central carry loop first:
    vline(img, 13, 8, 15, wood[0])
    vline(img, 14, 7, 16, wood[4])
    vline(img, 15, 7, 15, wood[2])

    # 4. RIGHT COMPARTMENT: Small Glass Jar of Green Pickles (x=18..25, y=9..20)
    # Placed inside right half of open tray so bottom sits inside tray (hidden below y=20 front rim)
    # Jar body (x=18..25, y=11..20)
    # Fill interior with pickled green gherkins & dark brine
    for y in range(12, 20):
        for x in range(19, 25):
            px(img, x, y, fol[2])  # deep brine green

    # Distinct lumpy little green pickles packed diagonally inside jar
    # Pickle 1 (front-left in jar)
    px(img, 19, 14, grn[4])
    px(img, 20, 14, grn[5])
    px(img, 19, 15, grn[3])
    px(img, 20, 15, grn[4])
    px(img, 20, 16, grn[3])
    px(img, 21, 17, grn[2])
    # Pickle 2 (upper-right in jar)
    px(img, 22, 13, fol[5])
    px(img, 23, 13, fol[6])
    px(img, 22, 14, fol[4])
    px(img, 23, 14, fol[5])
    px(img, 23, 15, fol[3])
    # Pickle 3 (lower-left/center)
    px(img, 19, 17, fol[5])
    px(img, 19, 18, fol[4])
    px(img, 20, 18, fol[3])
    px(img, 22, 17, grn[4])
    px(img, 23, 18, grn[2])

    # Glass jar outlines, specular highlights, and 3/4 rim
    vline(img, 18, 12, 19, glass[0])  # jar left glass outline
    vline(img, 25, 12, 19, glass[0])  # jar right glass outline
    px(img, 19, 11, glass[0])
    px(img, 24, 11, glass[0])
    # Bright vertical glass highlight on left curve of jar
    vline(img, 19, 13, 18, glass[6])
    px(img, 20, 13, glass[5])
    # Right glass refraction rim
    vline(img, 24, 13, 19, glass[3])

    # Jar neck & cork/wooden stopper lid in 3/4 top-down (x=19..24, y=8..11)
    # Glass collar rim at y=10..11
    hline(img, 19, 24, 11, glass[4])
    px(img, 19, 11, glass[5])
    px(img, 24, 11, glass[2])
    hline(img, 19, 24, 10, glass[5])
    px(img, 18, 10, glass[0])
    px(img, 25, 10, glass[0])

    # Cork / warm cedar lid top plane (y=8..9)
    hline(img, 20, 23, 8, cedar[0])
    hline(img, 19, 24, 9, cedar[4])
    px(img, 19, 9, cedar[0])
    px(img, 24, 9, cedar[0])
    px(img, 20, 9, cedar[6])
    px(img, 21, 9, cedar[5])

    # 5. Central Wooden Carry Handle Loop (Front arch & post, x=14..18, y=5..20)
    # Arching loop rising above caddy center (y=5..20)
    # Top arch curve
    hline(img, 14, 16, 5, wood[0])
    px(img, 13, 6, wood[0])
    px(img, 13, 7, wood[0])
    px(img, 17, 6, wood[0])
    px(img, 18, 7, wood[0])

    # Top plane of wood handle loop
    px(img, 14, 6, cedar[5])
    px(img, 15, 6, cedar[5])
    px(img, 16, 6, cedar[4])
    px(img, 14, 7, cedar[4])
    px(img, 16, 7, cedar[4])
    px(img, 17, 7, cedar[3])

    # Inner cutout of loop (ensuring open hole at x=15, y=9..15 shows dark background/fork)
    px(img, 15, 8, wood[0])
    vline(img, 15, 9, 15, wood[0])  # inner outline of front post

    # Front post of central handle descending into tray center divider (x=16..18, y=8..20)
    for y in range(8, 20):
        px(img, 16, y, cedar[4] if y < 14 else wood[5])
        px(img, 17, y, wood[3] if y < 15 else wood[2])
        px(img, 18, y, wood[0])

    # 6. LEFT COMPARTMENT: Three Broad Two-Pronged Wooden Pickle Forks (x=2..14, y=2..19)
    # Drawn with warm light-cedar/cream wood so they read crisply against dark background & blue tray.
    # Placed in the left compartment, leaning outward/upward at 3 distinct natural angles with long splayed two-pronged tines!

    cream = RAMP["cream"]

    # Fork A (Back-center-left, leaning slightly right-upward behind/near handle, tallest: y=2..18)
    # Shaft from (11,18) up to (11,9)
    for y in range(10, 19):
        px(img, 10, y, cedar[0])
        px(img, 11, y, cedar[5])
        px(img, 12, y, cedar[2])
    # Fork shoulder / U-base at y=8..9 (broad two-pronged head)
    hline(img, 9, 13, 9, cedar[4])
    px(img, 8, 9, cedar[0])
    px(img, 14, 9, cedar[0])
    hline(img, 9, 13, 8, cedar[5])
    px(img, 11, 8, cedar[0])  # U-notch base between the 2 prongs
    # Left long prong of Fork A: (9,7) -> (9,2)
    for y in range(3, 8):
        px(img, 8, y, cedar[0])
        px(img, 9, y, cream[5] if y < 6 else cedar[5])
        px(img, 10, y, cedar[0])
    px(img, 9, 2, cedar[0])
    # Right long prong of Fork A: (13,7) -> (13,2)
    for y in range(3, 8):
        px(img, 12, y, cedar[0])
        px(img, 13, y, cream[4] if y < 6 else cedar[4])
        px(img, 14, y, cedar[0])
    px(img, 13, 2, cedar[0])

    # Fork B (Leftmost fork, leaning strongly diagonally to the top-left! Shaft from (8,19) to (5,11), tines up-left to y=4)
    # Diagonal shaft
    shaft_b = [(8, 19), (8, 18), (7, 17), (7, 16), (6, 15), (6, 14), (5, 13), (5, 12)]
    for sx, sy in shaft_b:
        px(img, sx - 1, sy, wood[0])
        px(img, sx, sy, cedar[6])
        px(img, sx + 1, sy, cedar[3])
        px(img, sx + 2, sy, wood[0])
    # Broad two-pronged fork shoulder tilted left around (3..7, 10..11)
    px(img, 3, 11, wood[0])
    px(img, 4, 11, cedar[6])
    px(img, 5, 11, cedar[5])
    px(img, 6, 11, cedar[4])
    px(img, 7, 11, wood[0])
    px(img, 3, 10, cedar[6])
    px(img, 2, 10, wood[0])
    px(img, 5, 10, wood[0])  # U-gap between prongs
    px(img, 6, 10, cedar[5])
    px(img, 7, 10, wood[0])
    # Outer-left splayed tine of Fork B: going up-left from (3,9) to (2,4)
    tine_b1 = [(3, 9), (3, 8), (2, 7), (2, 6), (2, 5)]
    for tx, ty in tine_b1:
        px(img, tx - 1, ty, wood[0])
        px(img, tx, ty, cream[5])
        px(img, tx + 1, ty, wood[0])
    px(img, 2, 4, wood[0])
    # Inner-right splayed tine of Fork B: going up from (6,9) to (5,4)
    tine_b2 = [(6, 9), (6, 8), (5, 7), (5, 6), (5, 5)]
    for tx, ty in tine_b2:
        px(img, tx - 1, ty, wood[0])
        px(img, tx, ty, cream[4])
        px(img, tx + 1, ty, wood[0])
    px(img, 5, 4, wood[0])

    # Fork C (Front-mid-left fork, shorter/closer in foreground, tilted slightly forward-right: x=8..12, y=7..19)
    for y in range(14, 20):
        px(img, 8, y, dwood[0])
        px(img, 9, y, floor_col := RAMP["floorwood"][5])
        px(img, 10, y, RAMP["floorwood"][3])
        px(img, 11, y, dwood[0])
    # Broad shoulder of Fork C at y=12..13
    hline(img, 8, 11, 13, RAMP["floorwood"][4])
    px(img, 7, 13, dwood[0])
    px(img, 12, 13, dwood[0])
    px(img, 7, 12, dwood[0])
    px(img, 8, 12, RAMP["floorwood"][5])
    px(img, 9, 12, dwood[0])  # center U-gap
    px(img, 10, 12, dwood[0])
    px(img, 11, 12, RAMP["floorwood"][4])
    px(img, 12, 12, dwood[0])
    # Two long prongs of Fork C rising from y=11 up to y=7
    for y in range(8, 12):
        # Left prong at x=8
        px(img, 7, y, dwood[0])
        px(img, 8, y, cedar[6] if y < 10 else RAMP["floorwood"][5])
        px(img, 9, y, dwood[0])
        # Right prong at x=11
        px(img, 10, y, dwood[0])
        px(img, 11, y, cedar[5] if y < 10 else RAMP["floorwood"][4])
        px(img, 12, y, dwood[0])
    px(img, 8, 7, dwood[0])
    px(img, 11, 7, dwood[0])

    # 7. Squat Blue Wooden Tray Front Face & Top Rim (x=4..27, y=20..27)
    # Drawn AFTER the interior items so the front wall cleanly overlaps the bases of the forks, handle, and pickle jar!
    # STRICT RULE: No windows, panels, rivets, or face-like features on the front! Just clean horizontal painted wood planks.

    # Near Top Rim of front tray wall (y=20) - bright 3/4 top bevel catching top-left light
    hline(img, 5, 26, 20, blue[5])
    hline(img, 6, 17, 20, blue[5])
    hline(img, 18, 25, 20, blue[4])
    px(img, 4, 20, blue[0])
    px(img, 27, 20, blue[0])

    # Upper Edge Highlight of front face (y=21)
    hline(img, 5, 26, 21, blue[4])
    hline(img, 21, 26, 21, blue[3])

    # Main Front Face of blue wooden tray (y=22..26) - uninterrupted horizontal plank shading
    for y in range(22, 27):
        for x in range(5, 27):
            # Smooth top-left to bottom-right light falloff + subtle wood grain
            if y <= 23:
                col = blue[3] if x < 21 else blue[2]
            elif y == 24:
                # Single continuous horizontal plank seam across entire width (no boxes/panels!)
                col = blue[1]
            elif y == 25:
                col = blue[3] if x < 16 else blue[2]
            else:
                col = blue[1]
            px(img, x, y, col)

    # Subtle wood grain streaks along horizontal planks (asymmetric, organic)
    hline(img, 7, 13, 22, blue[4])
    hline(img, 16, 20, 23, blue[2])
    hline(img, 6, 11, 25, blue[4])
    hline(img, 19, 24, 25, blue[1])

    # Left vertical corner post highlight & outlines (x=4..5, y=21..27)
    vline(img, 4, 20, 26, blue[0])
    vline(img, 5, 21, 26, blue[4])
    px(img, 5, 26, blue[2])

    # Right vertical corner post shadow & outline (x=26..27, y=20..27)
    vline(img, 26, 21, 26, blue[1])
    vline(img, 27, 20, 26, blue[0])

    # Bottom outline of wooden tray + tiny corner feet (y=27..28)
    hline(img, 5, 26, 27, blue[0])
    # Tiny squat wooden corner feet integrated cleanly into base silhouette
    px(img, 5, 27, blue[1])
    px(img, 6, 27, blue[1])
    px(img, 5, 28, blue[0])
    px(img, 6, 28, blue[0])
    px(img, 25, 27, blue[1])
    px(img, 26, 27, blue[1])
    px(img, 25, 28, blue[0])
    px(img, 26, 28, blue[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cellar-cask-saddle": draw_cask_saddle(),
        "fa-pickle-fork-caddy": draw_pickle_fork_caddy(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()