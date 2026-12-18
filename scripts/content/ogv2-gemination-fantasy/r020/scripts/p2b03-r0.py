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
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def draw_cave_pearls():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    soil = PAL["soil"]
    cream = PAL["cream"]
    glass = PAL["glass"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Opaque soft contact shadow beneath mineral nest
    hline(img, 5, 26, 14, asphalt[1])
    hline(img, 7, 24, 14, ink[0])
    hline(img, 4, 5, 13, asphalt[1])
    hline(img, 26, 27, 13, asphalt[1])

    # Outer shallow brown mineral nest silhouette filled with soil[0] outline base
    nest_spans = {
        3: (7, 24),
        4: (5, 26),
        5: (3, 28),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (3, 28),
        11: (3, 28),
        12: (4, 27),
        13: (6, 25),
    }
    for y, (x1, x2) in nest_spans.items():
        hline(img, x1, x2, y, soil[0])

    # Upper/side rim interior of the mineral nest (lit from top-left)
    hline(img, 8, 16, 4, soil[4])
    hline(img, 17, 23, 4, soil[3])
    hline(img, 4, 7, 5, soil[5])
    hline(img, 8, 23, 5, soil[3])
    hline(img, 24, 27, 5, soil[3])
    hline(img, 3, 5, 6, soil[5])
    px(img, 3, 7, soil[4])
    hline(img, 26, 28, 6, soil[3])
    hline(img, 27, 28, 7, soil[2])

    # Dark water pool filling the shallow nest basin (forms crescent behind front lip)
    water_spans = {
        5: (6, 25),
        6: (4, 27),
        7: (4, 27),
        8: (5, 26),
        9: (7, 24),
    }
    for y, (x1, x2) in water_spans.items():
        for x in range(x1, x2 + 1):
            if y == 9 or x in (x1, x2):
                px(img, x, y, glass[0])
            elif y == 8:
                px(img, x, y, glass[1])
            else:
                px(img, x, y, glass[2])

    # Deeper shadow under pearls and subtle water meniscus reflections
    hline(img, 8, 23, 8, glass[1])
    hline(img, 9, 22, 9, glass[0])
    px(img, 5, 7, glass[3])
    px(img, 6, 8, glass[3])
    hline(img, 9, 10, 9, glass[3])
    px(img, 11, 9, glass[2])
    hline(img, 14, 16, 8, glass[3])
    px(img, 15, 8, glass[4])
    hline(img, 19, 20, 9, glass[2])
    px(img, 25, 7, glass[3])
    px(img, 24, 8, glass[2])

    # Raised front lip top ridge curving around the water crescent
    # Left rising flank of front lip
    px(img, 3, 8, soil[4])
    px(img, 4, 8, soil[5])
    hline(img, 4, 6, 9, soil[5])
    px(img, 3, 9, soil[3])
    # Center raised front lip top edge at y=10
    hline(img, 7, 13, 10, soil[5])
    hline(img, 14, 19, 10, soil[4])
    hline(img, 20, 24, 10, soil[3])
    # Slight organic mineral nodules along the lip
    px(img, 7, 9, soil[4])
    px(img, 12, 10, soil[5])
    px(img, 24, 9, soil[3])
    # Right rising flank of front lip
    hline(img, 25, 27, 9, soil[3])
    px(img, 28, 9, soil[2])
    px(img, 27, 8, soil[3])
    px(img, 28, 8, soil[2])

    # Front face of the mineral nest (y=10..12/13) with flowstone mineral ribs
    for x in range(4, 28):
        if x < 11:
            c_top = soil[4] if x % 3 != 0 else soil[3]
            c_bot = soil[3] if x % 2 == 0 else soil[2]
        elif x < 19:
            c_top = soil[3] if x % 3 != 1 else soil[4]
            c_bot = soil[2] if x % 2 == 0 else soil[1]
        else:
            c_top = soil[2] if x % 3 != 0 else soil[1]
            c_bot = soil[1]
        if 4 <= x <= 6 or 25 <= x <= 27:
            px(img, x, 10, c_top)
        if 4 <= x <= 27:
            px(img, x, 11, c_top if 7 <= x <= 24 else c_bot)
        if 5 <= x <= 26:
            px(img, x, 12, c_bot)

    # Restore outer 1px soil[0] contour along front/bottom
    px(img, 3, 10, soil[0])
    px(img, 28, 10, soil[0])
    px(img, 3, 11, soil[0])
    px(img, 28, 11, soil[0])
    px(img, 4, 12, soil[0])
    px(img, 27, 12, soil[0])
    hline(img, 6, 25, 13, soil[0])
    px(img, 5, 12, soil[1])
    px(img, 26, 12, soil[1])

    # Helper to draw a smooth shaded ivory cave pearl
    def draw_pearl(cx_left, y_top, width, height):
        # width=8, height=6 plump rounded pearl
        hline(img, cx_left + 2, cx_left + width - 3, y_top, cream[0])
        hline(img, cx_left + 1, cx_left + width - 2, y_top + 1, cream[0])
        for ry in range(2, height - 2):
            hline(img, cx_left, cx_left + width - 1, y_top + ry, cream[0])
        hline(img, cx_left + 1, cx_left + width - 2, y_top + height - 2, cream[0])
        hline(img, cx_left + 2, cx_left + width - 3, y_top + height - 1, cream[0])

        # Interior smooth spherical ivory shading (top-left light)
        # Row 1
        hline(img, cx_left + 2, cx_left + 3, y_top + 1, cream[6])
        hline(img, cx_left + 4, cx_left + width - 3, y_top + 1, cream[5])
        # Row 2
        px(img, cx_left + 1, y_top + 2, cream[5])
        hline(img, cx_left + 2, cx_left + 3, y_top + 2, cream[6])
        px(img, cx_left + 4, y_top + 2, cream[5])
        px(img, cx_left + 5, y_top + 2, cream[4])
        if width >= 8:
            px(img, cx_left + 6, y_top + 2, cream[3])
        # Row 3
        px(img, cx_left + 1, y_top + 3, cream[4])
        px(img, cx_left + 2, y_top + 3, cream[5])
        hline(img, cx_left + 3, cx_left + 4, y_top + 3, cream[4])
        px(img, cx_left + 5, y_top + 3, cream[3])
        if width >= 8:
            px(img, cx_left + 6, y_top + 3, cream[2])
        # Row 4 (if height == 7, extra smooth lower belly; if height == 6, bottom-2)
        if height == 7:
            px(img, cx_left + 1, y_top + 4, cream[3])
            hline(img, cx_left + 2, cx_left + 3, y_top + 4, cream[3])
            hline(img, cx_left + 4, cx_left + 5, y_top + 4, cream[2])
            px(img, cx_left + 6, y_top + 4, cream[1])
            hline(img, cx_left + 2, cx_left + 3, y_top + 5, cream[2])
            hline(img, cx_left + 4, cx_left + 5, y_top + 5, cream[1])
        else:
            hline(img, cx_left + 2, cx_left + 3, y_top + 4, cream[2])
            hline(img, cx_left + 4, cx_left + width - 3, y_top + 4, cream[1])

    # Three crowding cave pearls: center-back slightly higher, flanked snugly left & right
    draw_pearl(12, 1, 8, 7)  # Center pearl (x=12..19, y=1..7)
    draw_pearl(6, 2, 8, 6)   # Left pearl   (x=6..13,  y=2..7)
    draw_pearl(18, 2, 8, 6)  # Right pearl  (x=18..25, y=2..7)

    # Soften upper contact seams slightly with cream[1] while keeping crisp separation
    px(img, 13, 4, cream[1])
    px(img, 18, 4, cream[1])

    return img


def draw_crawler_board():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Contact shadow on ground beneath low board and rollers
    hline(img, 4, 27, 14, asphalt[1])
    hline(img, 5, 12, 14, ink[0])
    hline(img, 19, 26, 14, ink[0])
    hline(img, 7, 10, 15, ink[0])
    hline(img, 21, 24, 15, ink[0])
    # Deep clearance shadow beneath center span of board between the two broad rollers
    hline(img, 12, 18, 11, asphalt[0])

    # Far-side top ends of the two broad wooden rollers peeking 1px behind the board (y=1)
    for rx in (5, 19):
        px(img, rx, 1, wood[0])
        px(img, rx + 1, 1, wood[5])
        px(img, rx + 2, 1, wood[6])
        px(img, rx + 3, 1, wood[4])
        px(img, rx + 4, 1, wood[3])
        px(img, rx + 5, 1, wood[0])

    # Oak crawler board top plane (x=2..29, y=2..8) and front plank thickness (y=9..10)
    hline(img, 3, 28, 2, cedar[0])
    for y in range(3, 9):
        px(img, 2, y, cedar[0])
        px(img, 29, y, cedar[0])
        for x in range(3, 29):
            if y == 3:
                c = cedar[6] if x < 18 else cedar[5]
            elif y == 8:
                c = cedar[6] if x < 12 else (cedar[5] if x < 23 else cedar[4])
            else:
                c = cedar[5] if x < 14 else cedar[4]
            px(img, x, y, c)

    # Subtle oak plank seam and wood grain texture on exposed board ends
    hline(img, 3, 6, 5, cedar[3])
    hline(img, 23, 28, 5, cedar[3])
    px(img, 5, 4, cedar[6])
    px(img, 24, 7, cedar[3])
    # Steel corner bolts on left end
    px(img, 4, 4, steel[3])
    px(img, 4, 7, steel[2])
    # Carved carry-handle slot on right end of oak board
    rect(img, 25, 4, 26, 7, cedar[0])
    px(img, 25, 5, asphalt[0])
    px(img, 26, 5, asphalt[0])
    px(img, 25, 6, cedar[1])
    px(img, 26, 6, cedar[1])

    # Front thickness of the oak board (y=9..10)
    px(img, 2, 9, cedar[0])
    hline(img, 3, 15, 9, cedar[3])
    hline(img, 16, 28, 9, cedar[2])
    px(img, 29, 9, cedar[0])
    hline(img, 3, 28, 10, cedar[0])
    px(img, 3, 9, cedar[4])

    # Dark leather knee pad mounted on top of the oak board (x=7..22, y=3..7)
    hline(img, 8, 21, 3, darkwood[0])
    hline(img, 8, 21, 7, darkwood[0])
    vline(img, 7, 4, 6, darkwood[0])
    vline(img, 22, 4, 6, darkwood[0])
    # Supple twin-bolster cushioned leather shading
    hline(img, 8, 21, 4, darkwood[4])
    hline(img, 9, 12, 4, darkwood[5])
    hline(img, 16, 19, 4, darkwood[5])
    px(img, 14, 4, darkwood[3])
    px(img, 15, 4, darkwood[3])

    hline(img, 8, 21, 5, darkwood[3])
    px(img, 8, 5, darkwood[4])
    px(img, 14, 5, darkwood[1])
    px(img, 15, 5, darkwood[2])
    px(img, 21, 5, darkwood[2])

    hline(img, 8, 21, 6, darkwood[1])
    hline(img, 8, 11, 6, darkwood[2])
    px(img, 14, 6, darkwood[0])

    # Two broad wooden rollers underneath with round roller ends along the near side
    for x0 in (6, 20):
        # Broad cylindrical roller barrel depth visible just to the left-rear under board
        vline(img, x0 - 2, 10, 12, wood[0])
        px(img, x0 - 1, 10, wood[4])
        px(img, x0 - 1, 11, wood[3])
        px(img, x0 - 1, 12, wood[2])
        px(img, x0 - 1, 13, wood[0])

        # Small steel axle strap bracket on board edge flanking the roller
        px(img, x0, 9, steel[2])
        px(img, x0 + 5, 9, steel[1])

        # Round 6x6 wooden roller end face (x0..x0+5, y=9..14)
        hline(img, x0 + 1, x0 + 4, 9, wood[0])
        hline(img, x0 + 1, x0 + 4, 14, wood[0])
        vline(img, x0, 10, 13, wood[0])
        vline(img, x0 + 5, 10, 13, wood[0])

        # Turned wood end-grain shading inside the round 4x4 disk (x0+1..x0+4, y=10..13)
        px(img, x0 + 1, 10, wood[6])
        px(img, x0 + 2, 10, wood[6])
        px(img, x0 + 3, 10, wood[5])
        px(img, x0 + 4, 10, wood[4])

        px(img, x0 + 1, 11, wood[5])
        px(img, x0 + 4, 11, wood[3])

        px(img, x0 + 1, 12, wood[4])
        px(img, x0 + 4, 12, wood[2])

        px(img, x0 + 1, 13, wood[3])
        px(img, x0 + 2, 13, wood[3])
        px(img, x0 + 3, 13, wood[2])
        px(img, x0 + 4, 13, wood[1])

        # Central steel axle pin
        px(img, x0 + 2, 11, steel[4])
        px(img, x0 + 3, 11, steel[2])
        px(img, x0 + 2, 12, steel[1])
        px(img, x0 + 3, 12, steel[0])

    return img


def draw_survey_tripod():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    red = PAL["red"]
    steel = PAL["steel"]
    glass = PAL["glass"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Opaque soft contact shadows under each of the three splayed tripod feet
    # Back-left foot shadow around (3, 26)
    hline(img, 2, 6, 26, asphalt[1])
    hline(img, 3, 5, 26, ink[0])
    hline(img, 2, 5, 27, asphalt[1])
    # Back-right foot shadow around (28, 21)
    hline(img, 26, 30, 21, asphalt[1])
    hline(img, 27, 29, 21, ink[0])
    hline(img, 26, 29, 22, asphalt[1])
    # Front foot shadow around (21, 29)
    hline(img, 19, 23, 29, asphalt[1])
    hline(img, 20, 22, 29, ink[0])
    hline(img, 19, 23, 30, asphalt[1])
    hline(img, 20, 22, 30, ink[0])

    # 1) Back-left splayed yellow oak leg: from hinge (12, 14) down-left to (3, 26)
    for y in range(14, 24):
        xc = int(round(12.0 + (-7.0) * (y - 14) / 10.0))
        if y == 20:
            # Mid-leg steel clamp band
            px(img, xc - 2, y, steel[0])
            px(img, xc - 1, y, steel[4])
            px(img, xc, y, steel[2])
            px(img, xc + 1, y, steel[0])
        else:
            px(img, xc - 2, y, yellow[0])
            px(img, xc - 1, y, yellow[4] if y < 17 else yellow[3])
            px(img, xc, y, yellow[1] if 16 <= y <= 19 else yellow[2])
            px(img, xc + 1, y, yellow[0])
    # Pointed steel foot spike on back-left leg
    px(img, 3, 24, steel[0])
    px(img, 4, 24, steel[4])
    px(img, 5, 24, steel[2])
    px(img, 6, 24, steel[0])
    px(img, 3, 25, steel[0])
    px(img, 4, 25, steel[2])
    px(img, 5, 25, steel[0])
    px(img, 3, 26, steel[0])

    # 2) Back-right splayed yellow oak leg: from hinge (18, 13) out-right to (28, 21)
    for x in range(18, 26):
        yc = int(round(13.5 + (19.5 - 13.5) * (x - 18) / 7.0))
        if x == 23:
            px(img, x, yc - 1, steel[0])
            px(img, x, yc, steel[3])
            px(img, x, yc + 1, steel[1])
            px(img, x, yc + 2, steel[0])
        else:
            px(img, x, yc - 1, yellow[0])
            px(img, x, yc, yellow[3])
            px(img, x, yc + 1, yellow[1])
            px(img, x, yc + 2, yellow[0])
    # Pointed steel foot spike on back-right leg
    px(img, 26, 19, steel[0])
    px(img, 26, 20, steel[3])
    px(img, 26, 21, steel[0])
    px(img, 27, 20, steel[0])
    px(img, 27, 21, steel[2])
    px(img, 28, 21, steel[0])

    # 3) Cast steel tripod head plate (tribrach) at x=11..19, y=12..14
    hline(img, 12, 18, 12, steel[0])
    px(img, 11, 13, steel[0])
    hline(img, 12, 15, 13, steel[5])
    hline(img, 16, 18, 13, steel[3])
    px(img, 19, 13, steel[0])
    px(img, 11, 14, steel[0])
    hline(img, 12, 14, 14, steel[2])
    hline(img, 15, 18, 14, steel[1])
    px(img, 19, 14, steel[0])
    # Brass leveling thumbscrews under tribrach plate
    px(img, 13, 14, yellow[4])
    px(img, 18, 14, yellow[3])

    # 4) Front splayed yellow oak leg: from (16, 14) forward-right down to (21, 29)
    for y in range(15, 27):
        xc = int(round(16.0 + (20.5 - 16.0) * (y - 15) / 12.0))
        if y <= 21:
            px(img, xc - 2, y, yellow[0])
            px(img, xc - 1, y, yellow[4] if y < 19 else yellow[3])
            px(img, xc, y, yellow[1] if 17 <= y <= 20 else yellow[3])
            px(img, xc + 1, y, yellow[2])
            px(img, xc + 2, y, yellow[0])
        elif y == 22:
            # Mid-leg steel clamp collar
            px(img, xc - 2, y, steel[0])
            px(img, xc - 1, y, steel[5])
            px(img, xc, y, steel[3])
            px(img, xc + 1, y, steel[1])
            px(img, xc + 2, y, steel[0])
        else:
            px(img, xc - 1, y, yellow[0])
            px(img, xc, y, yellow[3])
            px(img, xc + 1, y, yellow[2] if y < 25 else yellow[1])
            px(img, xc + 2, y, yellow[0])
    # Pointed steel foot shoe on front leg
    px(img, 19, 27, steel[0])
    px(img, 20, 27, steel[5])
    px(img, 21, 27, steel[2])
    px(img, 22, 27, steel[0])
    px(img, 20, 28, steel[0])
    px(img, 21, 28, steel[3])
    px(img, 22, 28, steel[0])
    px(img, 21, 29, steel[0])

    # 5) Brass azimuthal yoke mounting the sighting tube above the head (x=13..17, y=9..12)
    for y in range(9, 13):
        px(img, 13, y, yellow[0])
        px(img, 14, y, yellow[4])
        px(img, 15, y, yellow[3])
        px(img, 16, y, yellow[1])
        px(img, 17, y, yellow[0])

    # 6) Ocular eyepiece at back-left of the sighting tube (x=7..9, y=4..7)
    vline(img, 7, 5, 6, steel[0])
    px(img, 8, 4, yellow[0])
    px(img, 8, 5, yellow[5])
    px(img, 8, 6, yellow[2])
    px(img, 8, 7, yellow[0])
    px(img, 9, 4, steel[0])
    px(img, 9, 5, steel[4])
    px(img, 9, 6, steel[2])
    px(img, 9, 7, steel[0])

    # 7) Short red sighting tube (x=9..18, y=2..10) angled forward-right in 3/4 view
    for x in range(9, 19):
        y_top = 2 + (x - 9) // 4
        if x == 9:
            vline(img, x, y_top + 1, y_top + 5, red[0])
            continue
        px(img, x, y_top, red[0])
        px(img, x, y_top + 1, red[4])
        px(img, x, y_top + 2, red[5] if x < 16 else red[4])
        px(img, x, y_top + 3, red[3])
        px(img, x, y_top + 4, red[2])
        px(img, x, y_top + 5, red[1])
        px(img, x, y_top + 6, red[0])

    # Brass focus knob on the near side of the red sighting tube
    px(img, 13, 6, yellow[5])
    px(img, 14, 6, yellow[3])
    px(img, 13, 7, yellow[2])
    px(img, 14, 7, yellow[0])

    # 8) Square brass hood jutting forward-right beyond the front leg (x=17..25, y=4..12)
    # 3/4 top plane of the square hood (y=4..5)
    hline(img, 17, 23, 4, yellow[0])
    px(img, 17, 5, yellow[0])
    hline(img, 18, 22, 5, yellow[4])
    px(img, 23, 5, yellow[5])
    px(img, 24, 5, yellow[0])

    # 3/4 left vertical side wall of the square hood (x=17..18, y=6..11)
    vline(img, 17, 6, 10, yellow[0])
    px(img, 17, 11, yellow[0])
    for y in range(6, 12):
        px(img, 18, y, yellow[3] if y < 9 else yellow[2])
    px(img, 18, 12, yellow[0])

    # Crisp 7x7 square front brass bezel (x=19..25, y=6..12)
    hline(img, 19, 24, 6, yellow[5])
    px(img, 25, 6, yellow[0])
    vline(img, 25, 7, 12, yellow[0])
    hline(img, 19, 24, 12, yellow[0])

    for y in range(7, 12):
        px(img, 19, y, yellow[5] if y < 9 else yellow[4])
        px(img, 24, y, yellow[3] if y < 9 else yellow[2])
    hline(img, 19, 21, 11, yellow[2])
    hline(img, 22, 24, 11, yellow[1])

    # Recessed 4x4 square interior (x=20..23, y=7..10) with glinting dark glass lens
    px(img, 20, 7, glass[0])
    px(img, 21, 7, glass[0])
    px(img, 22, 7, glass[0])
    px(img, 23, 7, yellow[1])

    px(img, 20, 8, glass[2])
    px(img, 21, 8, glass[5])
    px(img, 22, 8, glass[1])
    px(img, 23, 8, yellow[1])

    px(img, 20, 9, glass[3])
    px(img, 21, 9, glass[2])
    px(img, 22, 9, glass[1])
    px(img, 23, 9, yellow[1])

    px(img, 20, 10, yellow[2])
    px(img, 21, 10, yellow[2])
    px(img, 22, 10, yellow[1])
    px(img, 23, 10, yellow[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-pearls", (32, 16), draw_cave_pearls()),
        ("fa-crawler-board", (32, 16), draw_crawler_board()),
        ("fa-survey-tripod", (32, 32), draw_survey_tripod()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()