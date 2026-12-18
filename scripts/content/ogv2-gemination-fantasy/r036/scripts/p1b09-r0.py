import sys
import os
import math
import random
from pathlib import Path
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

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_canoe_paddle_settee():
    """
    fa-canoe-paddle-settee: 48x32 px.
    Three broad canoe paddle blades form the scalloped back of a two-seat birch settee,
    with a green wool pad stretched across its low plank seat.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Ramps:
    # Birch wood (pale silvery-cream with dark lenticels + warm golden-cream wood grain):
    # Use kinari / cream for pale birch wood & bark, cedar / cha for warm golden paddle blades/shafts,
    # green / midori / foliage for green wool pad, ink / asphalt for contact shadow.
    shadow_dark = PAL["ink"][0]
    shadow_mid = PAL["asphalt"][1]

    birch = PAL["cream"]     # [0]=#5e4f5c, [1]=#857466, [2]=#ab9a78, [3]=#cdbd92, [4]=#e4d6a8, [5]=#f2e8c4, [6]=#faf3dc
    paddle = PAL["cedar"]    # [0]=#3b2634, [1]=#5a3b38, [2]=#7a543e, [3]=#9a7048, [4]=#b88e5c, [5]=#d2ac78, [6]=#e6c898
    bark_dark = PAL["darkwood"][1]
    wool = PAL["foliage"]    # [0]=#0e2024, [1]=#163428, [2]=#204c2c, [3]=#2f6a36, [4]=#4b8c3c, [5]=#73b83e, [6]=#a4d468
    wool_alt = PAL["midori"] # subtle wool weave tones

    # 1. Soft opaque contact shadow on ground (y=28..30)
    d.ellipse([4, 27, 43, 30], fill=shadow_mid)
    d.ellipse([6, 28, 41, 30], fill=shadow_dark)
    # Trim extreme corners for pixel crispness
    put_px(img, 4, 27, (0, 0, 0, 0))
    put_px(img, 43, 27, (0, 0, 0, 0))

    # 2. Back legs (peeking slightly behind frame at y=24..27)
    fill_rect(img, 7, 24, 9, 27, birch[0])
    fill_rect(img, 8, 24, 8, 26, birch[2])
    fill_rect(img, 38, 24, 40, 27, birch[0])
    fill_rect(img, 39, 24, 39, 26, birch[1])

    # 3. Rear birch top rail / stretcher behind the paddle blades (y=10..13)
    fill_rect(img, 6, 11, 41, 14, birch[0])
    fill_rect(img, 7, 11, 40, 12, birch[4])
    fill_rect(img, 7, 13, 40, 13, birch[2])

    # 4. Three broad canoe paddle blades forming the scalloped backrest!
    # Center blade slightly taller or all three forming a distinct scalloped silhouette.
    # Each paddle has a broad rounded-shoulder blade at top (y=1..14) tapering to a neck/throat and shaft at y=14..17
    # Left paddle: center x=13 (width 11 -> x=8..18), top y=2
    # Middle paddle: center x=24 (width 12 -> x=18..29), top y=1 (slightly proud scalloped peak!)
    # Right paddle: center x=35 (width 11 -> x=30..40), top y=2
    paddles_spec = [
        (8, 18, 2),   # Left blade
        (30, 40, 2),  # Right blade
        (18, 29, 1),  # Center blade overlapping slightly or nestled cleanly
    ]

    for idx, (x0, x1, top_y) in enumerate(paddles_spec):
        w = x1 - x0 + 1
        cx = (x0 + x1) / 2.0
        # Draw blade silhouette from top_y down to y=16
        for y in range(top_y, 17):
            dy = y - top_y
            if dy == 0:
                inset = 3
            elif dy == 1:
                inset = 1
            elif dy in (2, 3, 4, 5, 6, 7):
                inset = 0
            elif dy in (8, 9):
                inset = 1
            elif dy in (10, 11):
                inset = 2
            else:
                # Taper into paddle throat/shaft toward seat back
                inset = max(3, (w // 2) - 2)

            lx = x0 + inset
            rx = x1 - inset
            for x in range(lx, rx + 1):
                is_edge = (x == lx or x == rx or y == top_y or (dy == 1 and (x <= lx + 1 or x >= rx - 1)) or (dy in (8, 10, 12) and (x == lx or x == rx)))
                if is_edge:
                    put_px(img, x, y, paddle[0])
                else:
                    # 3/4 top-left lighting across curved paddle blade + subtle central spine ridge!
                    rel = (x - lx) / max(1, (rx - lx))
                    mid_dist = abs(x - cx)
                    if dy == 1 or (dy == 2 and rel < 0.6):
                        col = paddle[6]  # top thickness catch-light of scalloped blade tip
                    elif mid_dist < 0.8 and dy < 12:
                        # Central paddle spine ridge highlight/shadow
                        col = paddle[5] if x <= cx else paddle[3]
                    elif rel < 0.35:
                        col = paddle[5] if dy < 7 else paddle[4]
                    elif rel < 0.72:
                        col = paddle[4] if dy < 9 else paddle[3]
                    else:
                        col = paddle[2] if dy < 10 else paddle[1]
                    put_px(img, x, y, col)

        # Add decorative heritage canoe-paddle tip band (red/green or dark cedar stripe) near top of blade
        band_y = top_y + 3
        for x in range(x0 + 1, x1):
            if img.getpixel((x, band_y)) != paddle[0]:
                col = PAL["aka"][4] if x < cx else PAL["aka"][2]
                put_px(img, x, band_y, col)
            if img.getpixel((x, band_y + 1)) != paddle[0] and (x == x0 + 1 or x == x1 - 1):
                pass
        # Thin cream/birch pinstripe below red band
        for x in range(x0 + 1, x1):
            if img.getpixel((x, band_y + 1)) != paddle[0]:
                put_px(img, x, band_y + 1, paddle[6] if x < cx else paddle[4])

    # Birch backrest side posts (stiles) framing left and right at x=5..7 and x=40..42 (y=6..17)
    for px_x0, is_left in [(5, True), (40, False)]:
        fill_rect(img, px_x0, 7, px_x0 + 2, 17, birch[0])
        # Finial cap top plane
        put_px(img, px_x0 + 1, 6, birch[0])
        put_px(img, px_x0 + 1, 7, birch[6])
        for y in range(8, 17):
            put_px(img, px_x0 + 1, y, birch[5] if is_left else birch[4])
            if y in (10, 14):
                # Birch bark dark lenticel fleck
                put_px(img, px_x0 + 1, y, birch[1])

    # 5. Low Plank Seat Base (3/4 top-down plane visible from y=14..22, front thickness y=22..25)
    # Outer birch plank seat deck: x=4..43, y=15..22
    fill_rect(img, 4, 15, 43, 25, birch[0])
    # Top plane of birch plank seat visible at left/right ends of the green wool pad
    for y in range(16, 22):
        # Left exposed birch plank top (x=5..8)
        for x in range(5, 9):
            put_px(img, x, y, birch[5] if y < 19 else birch[4])
        # Right exposed birch plank top (x=39..42)
        for x in range(39, 43):
            put_px(img, x, y, birch[4] if y < 19 else birch[3])
    # Plank seam line across exposed birch seat ends
    for x in [5, 6, 7, 8, 39, 40, 41, 42]:
        put_px(img, x, 19, birch[2])
    # Top-left bright bevel on seat left edge
    for x in range(5, 9):
        put_px(img, x, 16, birch[6])

    # Front apron / plank edge of birch seat (y=22..24)
    for x in range(5, 43):
        put_px(img, x, 22, birch[0])  # crisp front edge crease/outline under pad & plank top
        put_px(img, x, 23, birch[4] if x < 36 else birch[3])
        put_px(img, x, 24, birch[2] if x < 36 else birch[1])
        # Birch bark lenticel marks along front rail
        if x in (7, 16, 27, 38):
            put_px(img, x, 23, birch[1])
        if x in (12, 22, 33):
            put_px(img, x, 24, bark_dark)

    # 6. Green Wool Pad stretched across the two-seat low plank seat (x=8..39, y=15..23)
    # Top plane of wool pad: y=15..21, wrapping slightly over front lip at y=22..23!
    fill_rect(img, 8, 15, 39, 23, wool[0])
    for y in range(16, 22):
        for x in range(9, 39):
            # Subtle two-seat cushion tuft/contour + top-left lighting
            if y == 16:
                col = wool[5] if x < 33 else wool[4]
            elif y == 21:
                # Front bolster roll highlight before dropping over front edge
                col = wool[5] if x < 28 else wool[4]
            else:
                # Wool texture + subtle two-seat dimple divide around x=23..24
                if x in (23, 24) and y in (17, 18, 19, 20):
                    col = wool[2] if x == 23 else wool[4]
                elif x < 22:
                    col = wool[4] if (x + y) % 4 != 0 else wool_alt[4]
                else:
                    col = wool[3] if (x + y) % 4 != 0 else wool_alt[3]

                # Button tufts on left seat (x=16, y=18) and right seat (x=31, y=18)
                if (x == 16 and y == 18) or (x == 31 and y == 18):
                    col = wool[1]
                elif (x == 17 and y == 19) or (x == 32 and y == 19):
                    col = wool[5]
            put_px(img, x, y, col)

    # Front overhanging lip / stretched edge of green wool pad (y=22..23, x=9..38)
    for x in range(9, 39):
        put_px(img, x, 22, wool[2] if x < 30 else wool[1])
        # Tack/strap detail holding stretched pad at front edge
        if x in (11, 23, 24, 36):
            put_px(img, x, 23, paddle[3])
        else:
            put_px(img, x, 23, wool[0])

    # 7. Curved Birch Armrests on Left (x=2..7, y=11..22) and Right (x=40..45, y=11..22)
    # Left armrest (3/4 view shows top surface of arm rail sloping slightly forward + front post)
    fill_rect(img, 2, 12, 6, 15, birch[0])
    fill_rect(img, 3, 12, 5, 12, birch[0])
    for x in range(3, 6):
        put_px(img, x, 13, birch[6])
        put_px(img, x, 14, birch[4])
    # Left front arm support post down to front leg (x=3..5, y=15..29)
    fill_rect(img, 3, 15, 6, 29, birch[0])
    for y in range(15, 29):
        put_px(img, 4, y, birch[5] if y < 22 else birch[4])
        put_px(img, 5, y, birch[3] if y < 22 else birch[2])
        if y in (17, 21, 26):
            put_px(img, 4, y, birch[1])  # birch bark lenticel

    # Right armrest (x=41..45, y=12..15) + right front post/leg (x=41..44, y=15..29)
    fill_rect(img, 41, 12, 45, 15, birch[0])
    for x in range(42, 45):
        put_px(img, x, 13, birch[5])
        put_px(img, x, 14, birch[3])
    fill_rect(img, 41, 15, 44, 29, birch[0])
    for y in range(15, 29):
        put_px(img, 42, y, birch[4] if y < 22 else birch[3])
        put_px(img, 43, y, birch[2] if y < 22 else birch[1])
        if y in (18, 23, 27):
            put_px(img, 42, y, birch[1])

    # Center-front low support block / stretcher shadow under seat for solidity
    fill_rect(img, 22, 25, 25, 27, birch[0])
    put_px(img, 23, 25, birch[2])
    put_px(img, 23, 26, birch[1])

    return img


def draw_gamekeepers_cape_basket():
    """
    fa-gamekeepers-cape-basket: 32x32 px.
    A forest-green wool cape spills over the front of a broad open wicker hamper,
    with its pointed hood folded across one rim and a crescent of weave exposed behind it.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    shadow_dark = PAL["ink"][0]
    shadow_mid = PAL["asphalt"][1]

    # Wicker hamper ramp: warm golden rattan / willow weave (cha + straw/cedar accents)
    wicker = PAL["cha"]      # [0]=#24142a, [1]=#3d1f30, [2]=#5a2e33, [3]=#77423a, [4]=#95593f, [5]=#b47a4c, [6]=#d0a068, [7]=#e8c890
    straw = PAL["straw"]     # [0]=#3c3020, [1]=#5f5230, [2]=#857644, [3]=#aa9c5c, [4]=#cabe7c, [5]=#e4dca4
    # Forest-green wool cape: rich deep forest greens
    cape = PAL["foliage"]    # [0]=#0e2024, [1]=#163428, [2]=#204c2c, [3]=#2f6a36, [4]=#4b8c3c, [5]=#73b83e, [6]=#a4d468
    cape_mid = PAL["green"]  # [0]=#0e2a2c, [1]=#164838, [2]=#247048, [3]=#3c9858
    brass = PAL["yellow"]    # small clasp/collar button accent on cape

    # 1. Contact shadow under broad hamper + spilling cape hem (y=27..30)
    d.ellipse([2, 26, 29, 30], fill=shadow_mid)
    d.ellipse([4, 27, 27, 30], fill=shadow_dark)

    # 2. Broad Open Wicker Hamper Body (x=2..29, top rim oval y=4..14, front wall y=11..28)
    # Draw front/side basket body first (tapers very slightly from x=3..28 at y=10 to x=4..27 at y=27)
    for y in range(10, 28):
        taper = 1 if y > 21 else 0
        if y == 27:
            taper = 2
        lx = 3 + taper
        rx = 28 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 27:
                put_px(img, x, y, wicker[0])
            else:
                # Basket checkerboard wicker weave pattern shaded left-to-right (top-left light)
                rel = (x - lx) / max(1, (rx - lx))
                weave_hi = ((x // 2) + y) % 2 == 0
                if y == 26:
                    # Braided bottom foot rim
                    col = wicker[4] if rel < 0.5 else wicker[2]
                elif rel < 0.25:
                    col = wicker[6] if weave_hi else wicker[4]
                elif rel < 0.62:
                    col = wicker[5] if weave_hi else wicker[3]
                elif rel < 0.85:
                    col = wicker[4] if weave_hi else wicker[2]
                else:
                    col = wicker[2] if weave_hi else wicker[1]
                # Horizontal rib lines every 4 rows for unmistakable wicker hamper read
                if y in (15, 19, 23):
                    col = wicker[2] if rel < 0.6 else wicker[1]
                put_px(img, x, y, col)

    # Side rope/wicker carry handle ears on left (x=1..3, y=12..16) and right (x=28..30, y=12..16)
    for y in range(12, 16):
        put_px(img, 2, y, wicker[0])
        put_px(img, 3, y, wicker[6] if y < 14 else wicker[4])
        put_px(img, 29, y, wicker[0])
        put_px(img, 28, y, wicker[4] if y < 14 else wicker[2])
    put_px(img, 1, 13, wicker[0])
    put_px(img, 1, 14, wicker[0])
    put_px(img, 2, 13, wicker[5])
    put_px(img, 2, 14, wicker[3])
    put_px(img, 30, 13, wicker[0])
    put_px(img, 30, 14, wicker[0])
    put_px(img, 29, 13, wicker[3])
    put_px(img, 29, 14, wicker[1])

    # 3. Open Top Plane of Broad Wicker Hamper (3/4 oval x=2..29, y=3..13 -> 11px tall = ~38% of height!)
    # This clearly exposes the crescent of interior wicker weave at the back/right behind the cape & hood!
    cx_rim, cy_rim = 15.5, 8.2
    rx_Out, ry_Out = 13.5, 5.2
    rx_In, ry_In = 11.2, 3.6

    for y in range(2, 15):
        for x in range(1, 31):
            dx = (x - cx_rim) / rx_Out
            dy = (y - cy_rim) / ry_Out
            dist_out = dx * dx + dy * dy
            if dist_out <= 1.0:
                dx_i = (x - cx_rim) / rx_In
                dy_i = (y - (cy_rim + 0.3)) / ry_In
                dist_in = dx_i * dx_i + dy_i * dy_i

                if dist_out > 0.83:
                    # Outer outline of thick rolled wicker rim
                    put_px(img, x, y, wicker[0])
                elif dist_in >= 1.0:
                    # Thick braided wicker rim top plane!
                    # Diagonal rope-twist stripes along rolled rim
                    twist = ((x + y) % 3 == 0)
                    if y < cy_rim:
                        col = wicker[7] if not twist else wicker[5]
                        if x > 22:
                            col = wicker[6] if not twist else wicker[4]
                    else:
                        col = wicker[6] if (x < 18 and not twist) else (wicker[4] if x < 22 else wicker[3])
                    put_px(img, x, y, col)
                else:
                    # Exposed interior crescent of basket weave inside back wall!
                    # Back interior wall receives light on inner-right, shaded deep inside inner-left
                    weave_in = ((x + y) % 2 == 0)
                    if y <= 6:
                        # Upper crescent of interior back wall weave clearly visible!
                        if x < 14:
                            col = wicker[2] if weave_in else wicker[1]
                        elif x < 22:
                            col = wicker[4] if weave_in else wicker[2]
                        else:
                            col = wicker[5] if weave_in else wicker[3]
                    else:
                        # Deeper inside hamper cavity
                        col = wicker[2] if (x > 16 and weave_in) else wicker[1]
                    put_px(img, x, y, col)

    # Inner dark rim edge separating rolled rim from interior weave crescent
    for x in range(5, 27):
        for y in range(4, 9):
            dx_i = (x - cx_rim) / rx_In
            dy_i = (y - (cy_rim + 0.3)) / ry_In
            d2 = dx_i * dx_i + dy_i * dy_i
            if 0.82 <= d2 < 1.0 and y <= 7:
                put_px(img, x, y, wicker[1])

    # 4. Forest-Green Wool Cape bunched inside front/center-left of hamper & spilling over front rim!
    # Keep the back & upper-right crescent of weave (roughly y=3..8, x=10..27) cleanly exposed behind it!
    # Interior bunched wool body (x=6..23, y=7..12)
    cape_top_poly = [
        (7, 8), (11, 7), (16, 7), (21, 8), (23, 10),
        (23, 13), (7, 13)
    ]
    # Fill bunched top plane of wool cape sitting in basket
    for y in range(7, 14):
        for x in range(6, 24):
            # Mound shape leaving back crescent (y=4..7) and right rim (x=23..28) open
            in_mound = False
            if y == 7 and 10 <= x <= 18:
                in_mound = True
            elif y == 8 and 7 <= x <= 21:
                in_mound = True
            elif y >= 9 and 6 <= x <= 23:
                in_mound = True
            if in_mound:
                if y == 7 or (y == 8 and (x in (7, 8, 9, 19, 20, 21))):
                    put_px(img, x, y, cape[0])
                else:
                    # Rich wool folds on top plane
                    if y <= 9:
                        col = cape[5] if x < 16 else cape[4]
                    else:
                        col = cape[4] if x < 17 else cape[3]
                    # Deep fold crease curving toward the spill
                    if (x - y == 4) or (x + y == 26):
                        col = cape[2]
                    put_px(img, x, y, col)

    # 5. Cape Draping & Spilling Over the Front of the Wicker Hamper (x=6..23, y=12..29)
    # Asymmetrical heavy wool cascade with vertical/diagonal drapery pleats & curved scalloped hem at y=26..29
    hem_y_by_x = {
        6: 18,
        7: 22,
        8: 25,
        9: 27,
        10: 28,
        11: 28,
        12: 29,
        13: 29,
        14: 28,
        15: 27,
        16: 28,
        17: 29,
        18: 29,
        19: 28,
        20: 26,
        21: 24,
        22: 20,
        23: 15,
    }

    for x, max_y in hem_y_by_x.items():
        start_y = 11 if 8 <= x <= 21 else 12
        for y in range(start_y, max_y + 1):
            is_left_edge = (x == 6) or (x - 1 in hem_y_by_x and y > hem_y_by_x[x - 1])
            is_right_edge = (x == 23) or (x + 1 in hem_y_by_x and y > hem_y_by_x[x + 1])
            is_bottom_edge = (y == max_y)

            if is_left_edge or is_right_edge or is_bottom_edge:
                put_px(img, x, y, cape[0])
            else:
                # Top rollover highlight where cape spills over the front basket rim (y=11..13)
                if y in (11, 12):
                    col = cape[5] if x < 17 else cape[4]
                elif y == 13:
                    col = cape[4] if x < 18 else cape[3]
                else:
                    # Three thick vertical drapery folds across the spilled wool front!
                    # Fold 1 peak: x=9..11, valley: x=14..15, Fold 2 peak: x=16..18, shadow side: x=20..22
                    if x in (8, 9, 10):
                        col = cape[4] if y < 23 else cape[3]
                        if x == 9 and y < 21:
                            col = cape[5]
                    elif x in (11, 12, 13):
                        col = cape[3] if y < 25 else cape[2]
                    elif x in (14, 15):
                        # Deep vertical fold valley!
                        col = cape[1] if x == 14 else cape[2]
                    elif x in (16, 17, 18):
                        col = cape[4] if (x == 16 and y < 24) else cape[3]
                        if y >= 26:
                            col = cape[2]
                    else:
                        # Right shaded side of wool drape
                        col = cape[2] if x == 19 else cape[1]

                # Subtle gamekeeper loden wool trim border 1px above bottom hem!
                if y == max_y - 1:
                    col = PAL["moss"][3] if x < 16 else PAL["moss"][2]
                put_px(img, x, y, col)

    # Cast shadow of the spilled cape onto the exposed right wicker front face (x=21..24, y=16..27)
    for x in range(21, 25):
        top_sh = hem_y_by_x.get(x - 1, 16)
        for y in range(max(14, top_sh - 2), min(27, top_sh + 3)):
            cur = img.getpixel((x, y))
            if cur in (wicker[3], wicker[4], wicker[5], wicker[6]):
                put_px(img, x, y, wicker[1])

    # 6. Pointed Hood Folded Across One Rim (Left/Front-Left Rim, pointing decisively outward/left-down!)
    # Placed across left rim (x=1..14, y=5..16) so the upper-right crescent of weave (x=11..28, y=3..9)
    # remains unmistakably exposed behind it!
    # Hood crown rests on left rim around (8..13, 6..10), tapering to a crisp pointed tip at (1, 14)!
    hood_rows = {
        6:  (7, 12),
        7:  (5, 13),
        8:  (4, 14),
        9:  (3, 13),
        10: (3, 12),
        11: (2, 10),
        12: (2, 8),
        13: (1, 6),
        14: (1, 4),
        15: (1, 2),
    }
    for y, (hx0, hx1) in hood_rows.items():
        for x in range(hx0, hx1 + 1):
            is_outline = (
                y == 6
                or x == hx0
                or x == hx1
                or (y - 1 in hood_rows and (x < hood_rows[y - 1][0] or x > hood_rows[y - 1][1]))
                or (y + 1 in hood_rows and (x < hood_rows[y + 1][0] or x > hood_rows[y + 1][1]))
                or y == 15
            )
            if is_outline:
                put_px(img, x, y, cape[0])
            else:
                # Top-left lit wool hood plane folded over the rim, with a cuff fold opening along right edge
                if x >= hx1 - 2 and y <= 11:
                    # Folded-back hood opening cuff edge catching bright top light
                    col = cape[5] if y <= 9 else cape[4]
                elif y <= 8:
                    col = cape[5]
                elif x <= hx0 + 2:
                    col = cape[5] if y <= 11 else cape[4]
                else:
                    col = cape[3] if y <= 11 else cape[2]
                put_px(img, x, y, col)

    # Crisp interior fold crease line inside the folded hood + small brass neck clasp at (13, 11)
    put_px(img, 9, 9, cape[1])
    put_px(img, 8, 10, cape[1])
    put_px(img, 7, 11, cape[1])
    put_px(img, 6, 12, cape[2])
    # Brass collar clasp button near hood base
    put_px(img, 13, 11, brass[4])
    put_px(img, 14, 11, brass[2])

    return img


def draw_trail_biscuit_slab():
    """
    fa-trail-biscuit-slab: 32x16 px.
    Four thick square trail biscuits overlap like shingles on a bark-edged board,
    showing toasted corners above a single broken pale edge at the front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    shadow_dark = PAL["ink"][0]
    shadow_mid = PAL["asphalt"][1]

    # Bark-edged board:
    # Dark craggy live-edge bark along front/sides: darkwood + wood
    # Planed warm wood top surface of slab: cedar / cha
    bark = PAL["darkwood"]    # [0]=#140c14, [1]=#22141c, [2]=#331e22, [3]=#462a28, [4]=#5c3a30, [5]=#744e3c
    board = PAL["cedar"]      # [0]=#3b2634, [1]=#5a3b38, [2]=#7a543e, [3]=#9a7048, [4]=#b88e5c, [5]=#d2ac78, [6]=#e6c898

    # Trail biscuits (hardtack):
    # Baked golden-tan face: cream + cha/floorwood/orange toasted corners
    # Pale dry inner crumb at broken front edge: white/cream lightest shades (#faf3dc, #fcfaf4, #e4d6a8)
    biscuit = PAL["cream"]    # [0]=#5e4f5c, [1]=#857466, [2]=#ab9a78, [3]=#cdbd92, [4]=#e4d6a8, [5]=#f2e8c4, [6]=#faf3dc
    toast = PAL["floorwood"]  # [0]=#3c1e24, [1]=#5c3020, [2]=#804818, [3]=#a4662c, [4]=#c48a48, [5]=#dcb070
    crumb_hi = PAL["white"][6]
    crumb_mid = PAL["cream"][5]
    crumb_sh = PAL["cream"][3]

    # 1. Soft opaque contact shadow under the bark-edged slab (y=13..15, x=2..30)
    fill_rect(img, 3, 14, 28, 15, shadow_mid)
    fill_rect(img, 4, 14, 27, 14, shadow_dark)
    put_px(img, 2, 13, shadow_mid)
    put_px(img, 29, 13, shadow_mid)

    # 2. Bark-Edged Wooden Slab / Board in 3/4 Top-Down View (x=1..30, y=5..13)
    # Top plane of wooden board: y=5..10, live bark front & side edge: y=10..13 (plus rugged bark ends at x=1..3, 28..30)
    for y in range(5, 14):
        if y == 5:
            lx, rx = 4, 27
        elif y == 6:
            lx, rx = 2, 29
        elif y in (7, 8, 9, 10, 11):
            lx, rx = 1, 30
        elif y == 12:
            lx, rx = 2, 29
        else:  # y == 13
            lx, rx = 3, 28

        for x in range(lx, rx + 1):
            # Irregular organic live-edge notch on bark front
            if y == 13 and x in (9, 22):
                continue

            is_outline = (
                y == 5
                or x == lx
                or x == rx
                or y == 13
                or (y == 12 and x in (2, 9, 22, 29))
                or (y == 6 and x in (2, 3, 28, 29))
            )
            if is_outline:
                put_px(img, x, y, bark[0])
            elif y >= 10 or x <= 3 or x >= 28:
                # Craggy live-edge bark front face & end rind!
                if y == 10 and 4 <= x <= 27:
                    # Bark rim meeting planed wood top
                    col = bark[4] if (x % 3 != 0 and x < 22) else bark[3]
                else:
                    # Vertical rugged bark fissures
                    fissure = (x % 3 == 0)
                    if x < 16:
                        col = bark[2] if fissure else bark[4]
                    else:
                        col = bark[1] if fissure else bark[3]
                    if y == 12:
                        col = bark[1] if fissure else bark[2]
                put_px(img, x, y, col)
            else:
                # Planed golden-tan wood board top plane (y=6..9, x=4..27)
                grain = ((x + y * 3) % 5 == 0)
                if x < 18:
                    col = board[5] if not grain else board[4]
                else:
                    col = board[4] if not grain else board[3]
                put_px(img, x, y, col)

    # 3. Four Thick Square Trail Biscuits Overlapping Like Shingles (left-to-right or back-to-front shingle cascade!)
    # Drawn left-to-right overlapping like fallen dominoes/shingles across the slab,
    # with the 4th front-most right biscuit angled slightly forward and featuring a single broken pale edge at the front!
    # Wait: let's check both clarity and overlapping shingle read at 32x16:
    # Biscuit 1 (leftmost, bottom of shingle stack): x=4..11, y=2..9
    # Biscuit 2 (overlapping Biscuit 1):             x=9..16, y=2..9
    # Biscuit 3 (overlapping Biscuit 2):             x=14..21, y=2..10
    # Biscuit 4 (topmost/frontmost shingle on right-front, showing single broken pale edge at the front!): x=19..27, y=3..11
    # Let's check! Each biscuit is a thick square 3/4 top-down tile (~8x6 top plane + 2px thick front wall),
    # overlapping its left neighbor by 3px so a crisp dark shingle drop-shadow falls on the biscuit beneath,
    # toasted golden-brown corners glow at the corners of each square biscuit, AND the frontmost biscuit (or front edge)
    # has an unmistakable jagged pale broken crumb edge right at the front!

    biscuits = [
        # (x0, y0, x1, y1_top, y1_front, broken_front)
        (4,  2, 11, 7,  9, False),
        (9,  2, 16, 7,  9, False),
        (14, 2, 21, 8, 10, False),
        (19, 3, 27, 9, 11, True),
    ]

    for idx, (bx0, by0, bx1, by_top, by_front, is_broken) in enumerate(biscuits):
        # Cast 1px overlap shadow onto the biscuit/board immediately to its left (if idx > 0)
        if idx > 0:
            for sy in range(by0 + 1, by_front + 1):
                if 0 <= bx0 - 1 < 32 and 0 <= sy < 16:
                    prev = img.getpixel((bx0 - 1, sy))
                    if prev[3] == 255 and prev != bark[0] and prev != toast[0]:
                        put_px(img, bx0 - 1, sy, toast[1])

        for y in range(by0, by_front + 1):
            for x in range(bx0, bx1 + 1):
                # If frontmost biscuit has a single broken pale edge at the front,
                # carve a small jagged bite/snap notch at front-right corner (x=25..27, y=10..11) for realism
                if is_broken and y == by_front and x in (23, 26):
                    # Jagged fracture profile along bottom edge
                    put_px(img, x, y, toast[0])
                    continue

                is_top_edge = (y == by0)
                is_left_edge = (x == bx0)
                is_right_edge = (x == bx1)
                is_bot_edge = (y == by_front)

                if is_top_edge or is_left_edge or is_right_edge or is_bot_edge:
                    # Dark toasted biscuit outline (never #000000; uses toast[0] = #3c1e24)
                    put_px(img, x, y, toast[0])
                elif y <= by_top:
                    # 3/4 Top Plane of Thick Square Trail Biscuit!
                    # Base pale-golden baked biscuit dough
                    col = biscuit[5] if (x - bx0) < 4 else biscuit[4]
                    if y == by0 + 1 and (x - bx0) <= 5:
                        col = biscuit[6]  # crisp top-left bevel catch-light

                    # Toasted corners! Warm amber/russet-brown toasted corners on each square biscuit
                    dx_l = x - (bx0 + 1)
                    dx_r = (bx1 - 1) - x
                    dy_t = y - (by0 + 1)
                    dy_b = by_top - y

                    corner_dist = min(dx_l + dy_t, dx_r + dy_t, dx_l + dy_b, dx_r + dy_b)
                    if corner_dist == 0:
                        col = toast[2]  # deep rich toasted corner tip
                    elif corner_dist == 1:
                        col = toast[4]  # warm golden-amber toasted corner gradient
                    elif corner_dist == 2 and (dx_r <= 1 or dy_t == 0):
                        col = toast[5]

                    # Classic hardtack / trail-biscuit docked pinholes (2 dark docking pricks on top face)
                    mid_y = (by0 + 1 + by_top) // 2
                    if y == mid_y and x in (bx0 + 3, bx1 - 3):
                        col = toast[2]

                    # If broken front edge on Biscuit 4, make the fracture lip at y == by_top irregular & crisp pale!
                    if is_broken and y == by_top and (bx0 + 2) <= x <= (bx1 - 2):
                        col = crumb_hi if (x % 2 == 1) else biscuit[6]

                    put_px(img, x, y, col)
                else:
                    # Thick Front Edge Face of Trail Biscuit (2px tall thickness: y = by_top+1 .. by_front-1)
                    if is_broken and (bx0 + 1) <= x <= (bx1 - 1):
                        # Single broken pale inner-crumb edge at the front!
                        # Unmistakable chalky-pale biscuit interior contrast against toasted crust
                        if x in (bx0 + 1, bx1 - 1):
                            # Outer crust rind flanking the pale broken snap
                            col = toast[3]
                        else:
                            # Jagged pale dry crumb texture (#fcfaf4 / #faf3dc / #e4d6a8)
                            if (x + y) % 2 == 0:
                                col = crumb_hi
                            else:
                                col = biscuit[6] if x < 24 else crumb_mid
                    else:
                        # Normal intact baked & toasted front thickness wall on Biscuits 1..3
                        if x in (bx0 + 1, bx1 - 1):
                            col = toast[2]  # toasted vertical corner edge
                        else:
                            col = toast[4] if (x - bx0) < 4 else toast[3]
                    put_px(img, x, y, col)

    # Add 2 tiny pale biscuit crumbs resting on the dark board/bark right in front of the broken pale edge!
    put_px(img, 21, 12, biscuit[6])
    put_px(img, 24, 12, biscuit[5])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-canoe-paddle-settee": (draw_canoe_paddle_settee(), (48, 32)),
        "fa-gamekeepers-cape-basket": (draw_gamekeepers_cape_basket(), (32, 32)),
        "fa-trail-biscuit-slab": (draw_trail_biscuit_slab(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()