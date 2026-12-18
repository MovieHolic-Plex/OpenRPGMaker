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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, col)


def draw_life_ring():
    """
    fa-harbor-life-ring: 16x16 px.
    A thick cork ring lies flat with four vermilion canvas bands across its
    ivory top and a brown cork edge along the near curve.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    IV = PAL["cream"]    # 0..6 ivory canvas
    RD = PAL["red"]      # 0..5 vermilion bands
    CK = PAL["cedar"]    # 0..6 brown cork thickness
    SH = PAL["asphalt"]  # contact shadow

    # 1. Soft opaque contact shadow under the ring
    hline(img, 3, 12, 14, SH[1])
    hline(img, 5, 10, 15, SH[0])
    put(img, 2, 13, SH[1])
    put(img, 13, 13, SH[1])

    # 2. Inner hole back-wall cork thickness (seen through center opening in 3/4 view)
    hline(img, 6, 9, 6, CK[3])
    put(img, 5, 6, CK[2])
    put(img, 10, 6, CK[2])
    hline(img, 6, 9, 7, CK[1])

    # 3. Top elliptical ring face (y = 2..11, x = 1..14), hole at y=5..8, x=5..10
    top_spans = {
        2: [(5, 10)],
        3: [(3, 12)],
        4: [(2, 13)],
        5: [(1, 5), (10, 14)],
        6: [(1, 4), (11, 14)],
        7: [(1, 4), (11, 14)],
        8: [(1, 5), (10, 14)],
        9: [(2, 13)],
        10: [(3, 12)],
        11: [(5, 10)],
    }

    for y, spans in top_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                # Directional top-left lighting across ivory ring top
                d = (x - 4) + (y - 3) * 1.3
                if d < 3.5:
                    col = IV[6]
                elif d < 7.5:
                    col = IV[5]
                elif d < 11.5:
                    col = IV[4]
                else:
                    col = IV[3]
                put(img, x, y, col)

    # Outline top back & inner hole rim with dark ivory ramp
    for x in range(5, 11):
        put(img, x, 1, IV[0])
    put(img, 3, 2, IV[0])
    put(img, 4, 2, IV[0])
    put(img, 11, 2, IV[0])
    put(img, 12, 2, IV[0])
    put(img, 2, 3, IV[0])
    put(img, 13, 3, IV[0])
    put(img, 1, 4, IV[0])
    put(img, 14, 4, IV[0])
    for y in range(5, 9):
        put(img, 0, y, CK[0])
        put(img, 15, y, CK[0])

    # Inner hole crisp outline
    for x in range(6, 10):
        put(img, x, 5, IV[1])
        put(img, x, 8, IV[2])
    put(img, 5, 6, CK[0])
    put(img, 10, 6, CK[0])
    put(img, 5, 7, IV[1])
    put(img, 10, 7, IV[1])

    # 4. Brown cork front face along the near curve (3/4 depth)
    # Left descending curve
    put(img, 1, 9, CK[4])
    put(img, 1, 10, CK[2])
    put(img, 2, 10, CK[4])
    put(img, 2, 11, CK[3])
    put(img, 3, 11, CK[5])
    put(img, 4, 11, CK[5])
    put(img, 3, 12, CK[3])
    put(img, 4, 12, CK[4])
    # Center front cork face
    for x in range(5, 11):
        c_top = CK[5] if x < 8 else (CK[4] if x < 10 else CK[3])
        c_bot = CK[3] if x < 8 else CK[2]
        put(img, x, 12, c_top)
        put(img, x, 13, c_bot)
    # Cork grain speckles
    put(img, 6, 12, CK[3])
    put(img, 9, 12, CK[2])
    put(img, 7, 13, CK[4])

    # Right descending curve (shaded right side)
    put(img, 11, 11, CK[3])
    put(img, 12, 11, CK[2])
    put(img, 11, 12, CK[2])
    put(img, 12, 12, CK[1])
    put(img, 13, 10, CK[3])
    put(img, 13, 11, CK[1])
    put(img, 14, 9, CK[2])
    put(img, 14, 10, CK[1])

    # Bottom cork outline in CK[0]
    put(img, 0, 9, CK[0])
    put(img, 1, 11, CK[0])
    put(img, 2, 12, CK[0])
    put(img, 3, 13, CK[0])
    put(img, 4, 13, CK[0])
    for x in range(5, 11):
        put(img, x, 14, CK[0])
    put(img, 11, 13, CK[0])
    put(img, 12, 13, CK[0])
    put(img, 13, 12, CK[0])
    put(img, 14, 11, CK[0])
    put(img, 15, 9, CK[0])

    # 5. Four vermilion canvas bands across top & wrapping slightly over edges
    # Top/North band (x = 7..8, y = 1..5)
    put(img, 7, 1, RD[0])
    put(img, 8, 1, RD[0])
    for y in (2, 3, 4):
        put(img, 7, y, RD[4] if y < 4 else RD[3])
        put(img, 8, y, RD[3] if y < 4 else RD[2])
    put(img, 7, 5, RD[1])
    put(img, 8, 5, RD[1])

    # Bottom/South band (x = 7..8, y = 8..13, wrapping down front face)
    put(img, 7, 8, RD[2])
    put(img, 8, 8, RD[1])
    for y in (9, 10, 11):
        put(img, 7, y, RD[4])
        put(img, 8, y, RD[3])
    # Wrap onto front cork thickness
    put(img, 7, 12, RD[2])
    put(img, 8, 12, RD[1])
    put(img, 7, 13, RD[1])
    put(img, 8, 13, RD[0])
    put(img, 7, 14, RD[0])
    put(img, 8, 14, RD[0])

    # West/Left band (y = 6..7, x = 0..4)
    put(img, 0, 6, RD[0])
    put(img, 0, 7, RD[0])
    for x in (1, 2, 3, 4):
        put(img, x, 6, RD[4] if x < 4 else RD[3])
        put(img, x, 7, RD[3] if x < 4 else RD[2])
    put(img, 1, 8, RD[2])  # slight side wrap

    # East/Right band (y = 6..7, x = 11..15)
    for x in (11, 12, 13, 14):
        put(img, x, 6, RD[3] if x < 13 else RD[2])
        put(img, x, 7, RD[2] if x < 13 else RD[1])
    put(img, 15, 6, RD[0])
    put(img, 15, 7, RD[0])
    put(img, 14, 8, RD[1])  # slight side wrap

    return img


def draw_bellows_foghorn():
    """
    fa-harbor-bellows-foghorn: 32x32 px.
    Two brass foghorns flare from a squat blue iron base, with the upper horn
    pointing sideways and the lower horn showing a broad dark mouth toward the viewer.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    BL = PAL["tile"]       # 0..6 squat blue painted cast-iron base
    BR = PAL["yellow"]     # 0..5 polished brass horns
    BR_D = PAL["floorwood"]  # warm dark bronze-brown shadows inside horn mouth
    ST = PAL["steel"]      # 0..6 bolts / bellows fittings
    SH = PAL["asphalt"]    # contact shadow

    # 1. Ground contact shadow
    hline(img, 5, 26, 29, SH[1])
    hline(img, 4, 27, 30, SH[0])
    hline(img, 7, 24, 31, SH[1])

    # 2. Squat Blue Iron Base / Bellows Housing (x = 4..26, y = 17..29)
    # Base bottom flange / mounting plate (y = 26..29, x = 4..26)
    rect(img, 5, 26, 25, 27, BL[3])
    rect(img, 5, 28, 25, 28, BL[1])
    hline(img, 5, 25, 29, BL[0])
    put(img, 4, 27, BL[0])
    put(img, 4, 28, BL[0])
    put(img, 26, 27, BL[0])
    put(img, 26, 28, BL[0])
    # Highlight along top-left lip of flange
    hline(img, 5, 16, 26, BL[5])
    # Corner anchor bolts on base flange
    put(img, 6, 27, ST[5])
    put(img, 7, 27, ST[2])
    put(img, 23, 27, ST[4])
    put(img, 24, 27, ST[1])

    # Main squat iron chest / bellows box:
    # Top plane (3/4 perspective, y = 17..20, x = 6..24)
    hline(img, 7, 23, 16, BL[0])
    for y in range(17, 21):
        for x in range(6, 25):
            if x == 6 or x == 24:
                put(img, x, y, BL[0])
            else:
                shade = BL[5] if (x + y < 32) else BL[4]
                put(img, x, y, shade)
    # Bright top-left bevel highlight on iron housing
    hline(img, 7, 21, 17, BL[6])
    vline(img, 7, 17, 20, BL[6])

    # Front face of squat blue iron base (y = 21..25, x = 6..24)
    hline(img, 7, 23, 21, BL[4])  # front upper bevel
    for y in range(22, 26):
        for x in range(6, 25):
            if x == 6 or x == 24:
                put(img, x, y, BL[0])
            elif x < 10:
                put(img, x, y, BL[3])
            elif x < 19:
                put(img, x, y, BL[2])
            else:
                put(img, x, y, BL[1])

    # Recessed bellows / cast-iron panel ribs on right-front & left-front of base
    rect(img, 8, 22, 10, 24, BL[1])
    put(img, 8, 22, BL[4])
    # Bellows pleated leather/iron side folds visible inside housing slot (x=20..23, y=22..25)
    for y in (22, 24):
        hline(img, 20, 22, y, ST[2])
    for y in (23, 25):
        hline(img, 20, 22, y, BL[0])
    # Manual bellows lever stub on left side of base (x = 2..5, y = 20..22)
    hline(img, 3, 5, 20, ST[0])
    hline(img, 3, 5, 21, ST[5])
    hline(img, 3, 5, 22, ST[1])
    put(img, 2, 20, BR[0])
    put(img, 2, 21, BR[4])
    put(img, 2, 22, BR[1])

    # Manifold turret block on top of base where both horns mount (x = 9..17, y = 12..18)
    rect(img, 10, 12, 16, 14, BL[4])
    hline(img, 10, 15, 12, BL[5])
    hline(img, 10, 16, 11, BL[0])
    rect(img, 10, 15, 16, 18, BL[2])
    vline(img, 9, 12, 18, BL[0])
    vline(img, 17, 12, 18, BL[0])
    hline(img, 10, 16, 18, BL[1])
    # Brass collar ring at manifold base
    hline(img, 10, 16, 17, BR[2])
    put(img, 11, 17, BR[4])

    # 3. UPPER BRASS HORN (pointing sideways to the right, y = 2..13, x = 8..30)
    # Rear brass elbow curving up out of manifold (x = 8..13, y = 6..12)
    rect(img, 9, 7, 13, 11, BR[3])
    vline(img, 8, 7, 11, BR[0])
    put(img, 9, 6, BR[0])
    hline(img, 10, 13, 5, BR[0])
    # Highlight on curved elbow top-left
    put(img, 9, 7, BR[5])
    put(img, 10, 6, BR[5])
    hline(img, 10, 13, 7, BR[5])
    hline(img, 9, 12, 10, BR[2])
    hline(img, 9, 12, 11, BR[1])

    # Horizontal conical tube flaring toward right bell (x = 13..26)
    # Define top & bottom y bounds per x so it flares smoothly from 4px tall to 11px tall
    for x in range(13, 28):
        if x < 16:
            yt, yb = 6, 10
        elif x < 20:
            yt, yb = 5, 10
        elif x < 23:
            yt, yb = 4, 11
        elif x < 26:
            yt, yb = 3, 12
        else:
            yt, yb = 2, 13

        put(img, x, yt, BR[0])
        put(img, x, yb, BR[0])
        h = yb - yt - 1
        for i, y in enumerate(range(yt + 1, yb)):
            frac = i / max(1, h - 1)
            if frac < 0.22:
                col = BR[4]
            elif frac < 0.45:
                col = BR[5]  # specular highlight ridge along upper cylinder
            elif frac < 0.72:
                col = BR[3]
            elif frac < 0.9:
                col = BR[2]
            else:
                col = BR[1]
            put(img, x, y, col)

    # Brass reinforcing collar band around mid-tube (x = 16)
    vline(img, 16, 5, 11, BR[0])
    vline(img, 17, 6, 10, BR[4])
    put(img, 17, 6, BR[5])
    put(img, 17, 10, BR[1])

    # Flared right bell rim & foreshortened dark interior ellipse (x = 27..30, y = 1..14)
    # Rolled outer brass lip at x = 27..29
    vline(img, 27, 1, 14, BR[0])
    vline(img, 28, 1, 14, BR[4])
    put(img, 28, 1, BR[0])
    put(img, 28, 14, BR[0])
    put(img, 28, 2, BR[5])
    put(img, 28, 3, BR[5])
    put(img, 28, 12, BR[2])
    put(img, 28, 13, BR[1])

    # Side-facing oval bell mouth at x = 29..30 (angled slightly toward viewer in 3/4 view)
    vline(img, 29, 2, 13, BR_D[1])
    put(img, 29, 1, BR[0])
    put(img, 29, 14, BR[0])
    put(img, 29, 2, BR[3])
    put(img, 29, 13, BR[2])
    # Deep dark throat inside sideways horn
    vline(img, 29, 4, 11, BR_D[0])
    vline(img, 30, 3, 12, BR[0])
    vline(img, 30, 5, 10, BR[2])  # far inner brass edge catching light

    # 4. LOWER BRASS HORN (pointing forward toward viewer with broad dark mouth)
    # Short neck emerging forward/down from manifold (x = 11..19, y = 13..17)
    rect(img, 12, 13, 18, 15, BR[4])
    hline(img, 12, 17, 13, BR[5])
    vline(img, 11, 13, 16, BR[0])
    vline(img, 19, 13, 16, BR[0])

    # Broad circular/oval flared bell facing the viewer (center cx=15, cy=21, rx=6.5, ry=6)
    cx, cy = 15.0, 21.0
    for y in range(14, 28):
        for x in range(8, 23):
            dx = (x - cx) / 6.6
            dy = (y - cy) / 6.1
            r2 = dx * dx + dy * dy
            if r2 <= 1.05:
                if r2 >= 0.78:
                    # Outer outline of flared brass rim
                    put(img, x, y, BR[0])
                elif r2 >= 0.48:
                    # Broad rolled brass bell flange
                    if dx + dy < -0.35:
                        put(img, x, y, BR[5])
                    elif dx + dy < 0.25:
                        put(img, x, y, BR[4])
                    elif dx > 0.35 and dy > 0.35:
                        put(img, x, y, BR[2])
                    else:
                        put(img, x, y, BR[3])
                elif r2 >= 0.30:
                    # Inner funnel wall sloping into dark throat (lit on bottom-right by top-left light!)
                    if dx > 0.0 and dy > 0.0:
                        put(img, x, y, BR_D[3])
                    elif dx > -0.2 and dy > -0.2:
                        put(img, x, y, BR_D[2])
                    else:
                        put(img, x, y, BR_D[1])
                else:
                    # Deep broad dark mouth center
                    put(img, x, y, BR_D[0])

    # Extra crispness & top-plane brass Bridge connecting neck into upper rim of lower bell
    hline(img, 13, 17, 14, BR[0])
    hline(img, 12, 18, 15, BR[5])
    put(img, 11, 16, BR[5])
    put(img, 12, 16, BR[5])
    # Tiny specular glint on lower-right inner lip of bell rim
    put(img, 18, 24, BR[4])
    put(img, 19, 23, BR[4])

    return img


def draw_reefed_sail():
    """
    fa-harbor-reefed-sail: 32x16 px.
    An ochre sail lies folded into a long wedge with two tarred lashings across
    its top and thick canvas pleats exposed at the broad front end.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    OC = PAL["yellow"]     # 0..5 rich ochre sailcloth
    OC_W = PAL["straw"]    # muted dry canvas fold undertones
    RP = PAL["darkwood"]   # 0..5 dark tarred hemp lashings
    SH = PAL["asphalt"]    # contact shadow

    # Geometry:
    # Long folded wedge in 3/4 view:
    # - Broad pleated front-left end at x = 2..9, y = 4..13 (facing viewer/left-front)
    # - Tapering long body running right/back to x = 29, y = 5..11
    # - Clearly visible top plane (~40% height) + layered side/front canvas folds

    # 1. Contact shadow under the wedge
    hline(img, 3, 16, 14, SH[1])
    hline(img, 5, 13, 15, SH[0])
    hline(img, 17, 25, 13, SH[1])
    hline(img, 26, 29, 12, SH[1])

    # 2. Main Long Wedge Body (x = 7..29)
    for x in range(7, 30):
        # Taper top and bottom edges smoothly toward the right tail
        t = (x - 7) / 22.0  # 0.0 at broad end -> 1.0 at tail tip
        y_top = int(round(2.6 + t * 2.6))      # 3 -> 5
        y_mid = int(round(6.6 + t * 1.6))      # 7 -> 8 (ridge separating top plane & front face)
        y_bot = int(round(13.2 - t * 2.4))     # 13 -> 11

        # Top outline
        put(img, x, y_top, OC[0])
        # Bottom outline
        put(img, x, y_bot, OC[0])

        # Fill top plane (y_top+1 .. y_mid) - lit from top-left
        for y in range(y_top + 1, y_mid + 1):
            if y == y_top + 1 and x < 24:
                col = OC[5]
            elif x < 18:
                col = OC[4]
            elif x < 25:
                col = OC[3]
            else:
                col = OC[3]
            put(img, x, y, col)

        # Crease highlight along the front ridge of the top plane
        if y_mid > y_top + 1 and x < 26:
            put(img, x, y_mid, OC[5] if x < 17 else OC[4])

        # Fill front-facing folded side (y_mid+1 .. y_bot-1) showing layered canvas seam lines
        for y in range(y_mid + 1, y_bot):
            rel = y - (y_mid + 1)
            if rel == 0:
                col = OC[3]
            elif rel == 2:
                # Longitudinal fold crease running down the side of the wedge
                col = OC[1]
            elif rel == 3:
                col = OC[3] if x < 20 else OC[2]
            else:
                col = OC[2] if x < 22 else OC[1]
            put(img, x, y, col)

    # Close narrow tail end at x = 29..30
    vline(img, 29, 6, 10, OC[2])
    put(img, 29, 5, OC[0])
    put(img, 29, 11, OC[0])
    vline(img, 30, 7, 10, OC[0])
    put(img, 28, 8, OC[1])  # tail fold tuck

    # Subtle diagonal cloth tension wrinkles on top plane
    put(img, 14, 5, OC_W[3])
    put(img, 15, 5, OC_W[3])
    put(img, 21, 6, OC_W[3])
    put(img, 22, 6, OC_W[3])

    # 3. Broad Front End with Thick Exposed Canvas Pleats (x = 1..8, y = 3..13)
    # Draw 3 stacked S-folded thick canvas layers (top pleat, middle pleat, bottom pleat)
    # Outer left outline of stacked pleats
    put(img, 3, 3, OC[0])
    put(img, 4, 3, OC[0])
    put(img, 5, 3, OC[0])
    put(img, 6, 3, OC[0])

    # Top pleat loop (y = 4..6, x = 2..8)
    put(img, 2, 4, OC[0])
    put(img, 2, 5, OC[0])
    hline(img, 3, 7, 4, OC[5])  # bright top lip of upper fold
    hline(img, 3, 7, 5, OC[4])
    # Dark recessed fold cavity inside upper pleat
    hline(img, 3, 6, 6, OC[0])
    put(img, 7, 6, OC[1])
    put(img, 2, 6, OC[0])

    # Middle pleat loop (y = 7..9, x = 1..8) - protrudes slightly furthest left
    put(img, 1, 7, OC[0])
    put(img, 1, 8, OC[0])
    hline(img, 2, 7, 7, OC[5])  # bright rounded canvas fold edge
    put(img, 8, 7, OC[4])
    hline(img, 2, 6, 8, OC[3])
    put(img, 7, 8, OC[2])
    # Dark recessed fold cavity between middle and bottom pleat
    put(img, 1, 9, OC[0])
    hline(img, 2, 6, 9, OC[0])
    put(img, 7, 9, OC[1])

    # Bottom pleat loop resting on deck (y = 10..13, x = 1..8)
    put(img, 1, 10, OC[0])
    put(img, 1, 11, OC[0])
    put(img, 2, 12, OC[0])
    hline(img, 2, 6, 10, OC[4])  # rounded lower canvas roll catching light
    put(img, 7, 10, OC[3])
    hline(img, 2, 6, 11, OC[3])
    put(img, 7, 11, OC[2])
    hline(img, 3, 7, 12, OC[1])  # shaded underside of bottom pleat
    hline(img, 3, 7, 13, OC[0])  # bottom outline

    # Sewn hem / bolt-rope corner eyelet detail on front top pleat
    put(img, 8, 4, OC_W[4])
    put(img, 8, 5, OC_W[2])

    # 4. Two Tarred Lashings cinched tightly across top and down the front face
    # Slight cinch indentation on top silhouette at x = 12..13 and x = 21..22
    # Lashing 1 (near broad end, x = 11..13)
    put(img, 11, 3, RP[0])
    put(img, 12, 3, RP[0])
    # Across top plane (angled slightly for 3/4 perspective: x=11..12 at top -> x=12..13 at ridge)
    put(img, 11, 4, RP[4])
    put(img, 12, 4, RP[3])
    put(img, 11, 5, RP[4])
    put(img, 12, 5, RP[2])
    put(img, 12, 6, RP[4])
    put(img, 13, 6, RP[2])
    put(img, 12, 7, RP[5])  # knot highlight at front ridge
    put(img, 13, 7, RP[3])
    # Vertical wrap down front face (x = 12..13, y = 8..12)
    for y in range(8, 12):
        put(img, 12, y, RP[3] if y < 10 else RP[2])
        put(img, 13, y, RP[1])
    put(img, 12, 12, RP[0])
    put(img, 13, 12, RP[0])
    # Cinched canvas shadow adjacent to lashing 1
    vline(img, 14, 5, 11, OC[1])
    put(img, 10, 4, OC[5])

    # Lashing 2 (further toward tapered end, x = 20..22)
    put(img, 20, 4, RP[0])
    put(img, 21, 4, RP[0])
    # Across top plane
    put(img, 20, 5, RP[4])
    put(img, 21, 5, RP[2])
    put(img, 20, 6, RP[4])
    put(img, 21, 6, RP[2])
    put(img, 21, 7, RP[4])  # knot on ridge
    put(img, 22, 7, RP[2])
    # Vertical wrap down front face (x = 21..22, y = 8..11)
    for y in range(8, 11):
        put(img, 21, y, RP[3] if y == 8 else RP[2])
        put(img, 22, y, RP[1])
    put(img, 21, 11, RP[0])
    put(img, 22, 11, RP[0])
    # Cinched canvas shadow adjacent to lashing 2
    vline(img, 23, 6, 10, OC[1])
    put(img, 19, 5, OC[4])

    return img


def verify_sprite(name, img, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-life-ring", (16, 16), draw_life_ring()),
        ("fa-harbor-bellows-foghorn", (32, 32), draw_bellows_foghorn()),
        ("fa-harbor-reefed-sail", (32, 16), draw_reefed_sail()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()