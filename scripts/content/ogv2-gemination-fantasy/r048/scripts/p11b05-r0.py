import sys
import os
import math
import random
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = set()
for ramp in P.values():
    for r, g, b, _ in ramp:
        VALID_RGB.add((r, g, b))


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(0.001, rx)
            dy = (y - cy) / max(0.001, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def draw_washstand():
    # 32x48 px: Narrow blue-teak washstand in 3/4 top-down view,
    # white enamel basin set into wooden top, pitcher standing inside basin,
    # brass towel rail with folded cloth on the left side, single paneled cupboard door below.
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    tile = P["tile"]          # blue-painted teak cabinet body
    wood = P["wood"]          # warm teak countertop & accents
    cedar = P["cedar"]        # light wood highlights
    white = P["white"]        # white enamel basin & jug
    cwhite = P["coolwhite"]   # jug ceramic & towel
    yellow = P["yellow"]      # brass fittings & towel rail
    asph = P["asphalt"]       # contact shadow
    red = P["red"]            # nautical stripe on towel
    blue = P["blue"]          # blue enamel rim / pitcher stripe

    # 1. Soft opaque contact shadow on floor (y=43..46)
    fill_ellipse(img, 16.5, 45.0, 11.5, 2.2, asph[1])
    fill_ellipse(img, 16.5, 44.5, 9.5, 1.5, asph[0])

    # 2. Wooden backsplash / gallery rail at back of top plane (y=4..10, x=7..25)
    # Outline in wood[0]
    fill_rect(img, 7, 5, 25, 10, wood[0])
    # arched center crest on gallery backsplash
    fill_rect(img, 11, 4, 21, 5, wood[0])
    fill_rect(img, 12, 5, 20, 9, wood[4])
    fill_rect(img, 8, 6, 24, 9, wood[4])
    # Top highlight of gallery rail
    fill_rect(img, 12, 5, 20, 5, cedar[4])
    fill_rect(img, 8, 6, 11, 6, cedar[4])
    fill_rect(img, 21, 6, 24, 6, wood[5])
    # Right side thickness of backsplash
    fill_rect(img, 24, 6, 24, 9, wood[2])
    # Subtle plank shadow line above counter
    fill_rect(img, 8, 9, 24, 9, wood[2])

    # 3. Cabinet main lower body (x=7..25, y=21..42) + 4 legs (y=42..45)
    # Left front leg (x=7..9, y=41..45) & Right front leg (x=23..25, y=41..45)
    fill_rect(img, 7, 21, 25, 42, tile[0])
    fill_rect(img, 7, 42, 10, 45, tile[0])
    fill_rect(img, 22, 42, 25, 45, tile[0])
    # Leg fills
    fill_rect(img, 8, 42, 9, 44, tile[3])
    put(img, 8, 42, tile[4])
    fill_rect(img, 23, 42, 24, 44, tile[1])
    put(img, 23, 42, tile[2])

    # Cabinet front plane fill (x=8..24, y=22..41)
    fill_rect(img, 8, 22, 24, 41, tile[3])
    # Left vertical stile highlight, right vertical stile shade (top-left lighting)
    fill_rect(img, 8, 22, 9, 41, tile[4])
    fill_rect(img, 23, 22, 24, 41, tile[1])
    fill_rect(img, 22, 22, 22, 41, tile[2])
    # Under-counter shadow across top of cabinet front
    fill_rect(img, 8, 22, 24, 23, tile[1])

    # Upper faux-drawer apron / basin housing panel (y=24..27) with brass corner brackets
    fill_rect(img, 10, 24, 22, 27, tile[2])
    fill_rect(img, 10, 24, 21, 24, tile[4])
    fill_rect(img, 10, 27, 22, 27, tile[0])
    # Small brass escutcheon / trim on apron (single centered plate - NO twin eyes!)
    put(img, 16, 25, yellow[3])
    put(img, 16, 26, yellow[1])

    # Horizontal rail between apron and cupboard door
    fill_rect(img, 8, 28, 24, 28, tile[3])
    put(img, 8, 28, tile[4])
    put(img, 24, 28, tile[1])

    # Single Cupboard Door below (x=10..22, y=29..40)
    fill_rect(img, 10, 29, 22, 40, tile[0])      # door seam outline
    fill_rect(img, 11, 30, 21, 39, tile[3])      # door frame
    fill_rect(img, 11, 30, 20, 30, tile[5])      # top lit edge of door frame
    fill_rect(img, 11, 30, 11, 39, tile[4])      # left lit edge of door frame
    fill_rect(img, 21, 31, 21, 39, tile[1])      # right shaded edge
    fill_rect(img, 11, 39, 21, 39, tile[1])      # bottom shaded edge

    # Recessed louvered/slatted teak door inner panel (x=13..19, y=32..37)
    fill_rect(img, 12, 31, 20, 38, tile[1])      # inner bevel dark
    fill_rect(img, 13, 32, 19, 37, tile[2])      # recessed panel base
    for sy in (33, 35, 37):
        fill_rect(img, 13, 32 if sy == 32 else sy, 19, sy, tile[1])
        fill_rect(img, 13, sy - 1, 18, sy - 1, tile[3])
    # Right-side brass door hinges (x=22, y=31 & 38) and left-side brass knob (x=12, y=35)
    put(img, 22, 31, yellow[2])
    put(img, 22, 38, yellow[2])
    put(img, 12, 34, yellow[4])
    put(img, 12, 35, yellow[2])

    # Bottom skirt molding (y=41..42)
    fill_rect(img, 10, 41, 22, 41, tile[2])
    fill_rect(img, 11, 42, 21, 42, tile[0])

    # 4. Teak Wooden Top Plane (3/4 top-down perspective: y=9..21, clearly 13px deep!)
    # Overhangs cabinet by 1px on left and right (x=6..26)
    fill_rect(img, 6, 9, 26, 21, wood[0])        # dark wood outline
    # Top surface (y=10..18, x=7..25)
    fill_rect(img, 7, 10, 25, 18, wood[5])
    # Wood grain planks and top-left illumination on counter surface
    fill_rect(img, 7, 10, 25, 11, cedar[4])
    fill_rect(img, 7, 10, 9, 18, cedar[4])
    fill_rect(img, 23, 11, 25, 18, wood[4])
    # Subtle horizontal wood grain lines
    for gx in range(8, 24, 3):
        put(img, gx, 13, wood[4])
        put(img, gx + 1, 16, wood[4])
    # Front thickness / bullnose edge of wooden countertop (y=19..20, x=7..25)
    fill_rect(img, 7, 19, 25, 19, wood[3])
    fill_rect(img, 7, 19, 14, 19, wood[4])
    fill_rect(img, 7, 20, 25, 20, wood[2])
    put(img, 25, 19, wood[1])
    put(img, 25, 20, wood[1])

    # 5. Side Brass Towel Rail & Hanging Striped Harbor Towel on LEFT side (x=2..6, y=18..36)
    # Brass brackets mounting to cabinet side at y=19 and y=20
    put(img, 5, 19, yellow[1])
    put(img, 6, 19, yellow[2])
    put(img, 3, 18, yellow[0])
    put(img, 4, 18, yellow[4])
    put(img, 5, 18, yellow[3])
    put(img, 2, 19, yellow[0])
    put(img, 3, 19, yellow[5])
    put(img, 2, 20, yellow[0])
    put(img, 3, 20, yellow[2])

    # Hanging folded linen towel draped over the brass rail (x=2..6, y=20..35)
    fill_rect(img, 2, 20, 6, 35, cwhite[0])      # coolwhite dark outline
    fill_rect(img, 3, 20, 5, 34, cwhite[4])      # main towel cloth
    fill_rect(img, 3, 20, 3, 33, cwhite[5])      # lit left fold
    fill_rect(img, 5, 21, 5, 34, cwhite[2])      # shaded inner fold near cabinet
    # Vertical fold crease
    for ty in range(24, 34):
        if ty % 2 == 0:
            put(img, 4, ty, cwhite[3])
    # Red harbor weave stripe near bottom hem of towel (y=31..32)
    put(img, 3, 31, red[4])
    put(img, 4, 31, red[3])
    put(img, 5, 31, red[2])
    # Fringed towel bottom edge (y=35)
    put(img, 2, 35, (0, 0, 0, 0))
    put(img, 3, 35, cwhite[1])
    put(img, 4, 35, cwhite[0])
    put(img, 5, 35, cwhite[1])
    put(img, 6, 35, (0, 0, 0, 0))

    # Also a small brass hook / rail knob on the right side for silhouette richness (x=26..27, y=19..21)
    put(img, 26, 19, yellow[3])
    put(img, 27, 19, yellow[0])
    put(img, 26, 20, yellow[1])

    # 6. White Enamel Basin set into the wooden top (centered around cx=16.5, cy=14.5)
    # Outer dark enamel/rim outline
    fill_ellipse(img, 16.5, 14.5, 7.2, 4.3, white[0])
    # Rolled white enamel outer rim
    fill_ellipse(img, 16.5, 14.4, 6.4, 3.6, white[5])
    # Top-left bright specular highlight on rolled rim, bottom-right rim shade
    fill_ellipse(img, 15.8, 13.8, 5.8, 3.1, white[6])
    # Blue enamel trim line around outer lip
    for x in range(11, 23):
        put(img, x, 18, blue[2] if x > 16 else blue[3])
    # Basin interior cavity (shaded bowl curving inward: lit on bottom-right interior wall, shaded under top-left rim)
    fill_ellipse(img, 16.5, 14.6, 5.0, 2.5, cwhite[2])
    fill_ellipse(img, 16.8, 14.9, 4.3, 2.0, cwhite[3])
    fill_ellipse(img, 17.2, 15.1, 3.2, 1.4, white[5])
    # Inner under-rim shadow at top-left of bowl
    for bx in range(13, 19):
        put(img, bx, 12, cwhite[1])
    put(img, 12, 13, cwhite[1])
    put(img, 12, 14, cwhite[1])

    # 7. Ceramic Water Jug / Pitcher standing upright inside the basin!
    # Placed slightly right-of-center (cx=17) with handle on right and spout on left, breaking the top silhouette cleanly.
    # Jug shadow inside basin
    fill_ellipse(img, 16.5, 15.5, 3.4, 1.3, cwhite[1])

    # Jug plump belly (x=13..20, y=8..15) + narrow neck & flared spout (y=3..8)
    # Outline of jug belly
    fill_ellipse(img, 16.5, 11.8, 3.8, 3.6, cwhite[0])
    # Outline of jug neck & top mouth (x=14..19, y=3..8)
    fill_rect(img, 14, 4, 19, 8, cwhite[0])
    # Spout lip jutting left at y=3..5
    put(img, 13, 3, cwhite[0])
    put(img, 13, 4, cwhite[0])
    put(img, 14, 3, cwhite[0])
    fill_rect(img, 15, 3, 18, 3, cwhite[0])

    # Jug handle curving out on the right (x=20..22, y=5..11)
    put(img, 20, 5, cwhite[0])
    put(img, 21, 5, cwhite[0])
    put(img, 22, 6, cwhite[0])
    put(img, 22, 7, cwhite[0])
    put(img, 22, 8, cwhite[0])
    put(img, 22, 9, cwhite[0])
    put(img, 21, 10, cwhite[0])
    put(img, 20, 10, cwhite[0])
    # Handle highlight pixels
    put(img, 20, 6, white[5])
    put(img, 21, 6, white[5])
    put(img, 21, 7, cwhite[4])
    put(img, 21, 8, cwhite[3])
    put(img, 21, 9, cwhite[2])

    # Jug body shading (left lit white[6]/white[5], middle cwhite[4], right cwhite[2])
    fill_ellipse(img, 16.5, 11.8, 2.9, 2.8, cwhite[4])
    fill_rect(img, 15, 5, 18, 9, cwhite[4])
    # Left highlight column along neck & belly
    fill_rect(img, 15, 5, 16, 13, white[5])
    put(img, 14, 10, white[5])
    put(img, 14, 11, white[6])
    put(img, 15, 10, white[6])
    put(img, 15, 11, white[6])
    put(img, 15, 6, white[6])
    # Spout highlight
    put(img, 14, 4, white[6])
    # Jug mouth opening (3/4 top-down dark interior hollow at y=4)
    put(img, 15, 4, cwhite[2])
    put(img, 16, 4, cwhite[1])
    put(img, 17, 4, cwhite[1])
    put(img, 18, 4, cwhite[3])

    # Right side shading on jug neck and belly
    fill_rect(img, 18, 5, 18, 13, cwhite[2])
    put(img, 19, 10, cwhite[2])
    put(img, 19, 11, cwhite[2])
    put(img, 19, 12, cwhite[1])
    put(img, 17, 14, cwhite[3])
    put(img, 18, 14, cwhite[2])

    # Classic cobalt-blue nautical band around jug belly (y=11..12)
    put(img, 14, 11, blue[4])
    put(img, 15, 12, blue[4])
    put(img, 16, 12, blue[3])
    put(img, 17, 12, blue[3])
    put(img, 18, 12, blue[2])
    put(img, 19, 11, blue[1])

    return img


def draw_whelk_chair():
    # 32x32 px: Carved chalk-white giant spiral whelk shell lying sideways on two carved oak feet.
    # To avoid ANY ghost/visor reading:
    # - Asymmetric sideways gastropod silhouette: narrow pointed spiral spire/apex extending clearly
    #   to the TOP-RIGHT / RIGHT (whorls stepping 1 -> 2 -> 3 -> body whorl), and flared siphonal
    #   lip sweeping out on the LEFT.
    # - The shell spiral whorls sit prominently across the upper top plane with carved diagonal ribs
    #   and clear spiral suture grooves wrapping around the cone.
    # - Broad scalloped shell aperture opens forward-left in 3/4 view, revealing the warm pearl/cream
    #   nacre interior lining and a plump tufted blue/teal seat cushion (with button dimples & piping,
    #   never a flat horizontal visor bar).
    # - Two sturdy carved oak cradle feet sit visibly underneath on left and right.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cream = P["cream"]        # warm chalk-white carved whelk exterior
    white = P["white"]        # bright chalk highlights on shell ridges
    kinari = P["kinari"]      # warm inner shell nacre / lip lining
    wood = P["wood"]          # carved oak cradle feet
    cedar = P["cedar"]        # oak foot highlights
    teal = P["teal"]          # teal-blue velvet cushion
    blue = P["blue"]          # deep blue cushion tufting & piping
    asph = P["asphalt"]       # floor contact shadow

    # 1. Floor contact shadow (y=27..30)
    fill_ellipse(img, 15.5, 28.5, 12.5, 2.2, asph[1])
    fill_ellipse(img, 15.5, 28.2, 9.5, 1.4, asph[0])

    # 2. Two Carved Oak Cradle Feet underneath the sideways shell (y=24..29)
    # Left oak paw/cradle foot (x=5..11, y=24..29)
    fill_rect(img, 5, 25, 11, 28, wood[0])
    put(img, 4, 27, wood[0])
    put(img, 4, 28, wood[0])
    fill_rect(img, 5, 29, 9, 29, wood[0])
    fill_rect(img, 6, 25, 10, 27, wood[4])
    fill_rect(img, 5, 27, 8, 28, wood[5])
    put(img, 5, 27, cedar[4])
    put(img, 6, 26, cedar[4])
    fill_rect(img, 9, 26, 10, 28, wood[2])

    # Right oak paw/cradle foot (x=19..25, y=24..29)
    fill_rect(img, 19, 25, 25, 28, wood[0])
    put(img, 26, 27, wood[0])
    put(img, 26, 28, wood[0])
    fill_rect(img, 21, 29, 25, 29, wood[0])
    fill_rect(img, 20, 25, 24, 27, wood[3])
    fill_rect(img, 21, 27, 25, 28, wood[4])
    put(img, 20, 26, wood[2])
    put(img, 25, 28, wood[2])

    # Wooden stretcher beam connecting the cradle under the shell belly (x=11..19, y=26..27)
    fill_rect(img, 11, 26, 19, 27, wood[0])
    fill_rect(img, 11, 26, 19, 26, wood[2])

    # 3. Sideways Spiral Whelk Shell - built from overlapping dextral whorls tapering toward top-right!
    # Whorl 4 (pointed apex tip at top-right: x=26..30, y=5..9)
    # Whorl 3 (small upper spire whorl: cx=25.0, cy=8.5, rx=3.2, ry=3.0)
    # Whorl 2 (mid spire whorl: cx=21.5, cy=10.0, rx=5.2, ry=4.8)
    # Whorl 1 (sub-body whorl: cx=17.0, cy=11.5, rx=7.8, ry=6.8)
    # Body Whorl (main broad shell chamber & flared left siphonal canal: cx=12.5, cy=15.5, rx=10.5, ry=9.5)

    # Draw outer dark shell silhouette first (cream[0])
    # Flared left siphonal canal / wing lip (sweeping left-upward at x=1..6, y=11..21)
    fill_ellipse(img, 5.5, 16.0, 4.5, 5.2, cream[0])
    put(img, 1, 14, cream[0])
    put(img, 1, 15, cream[0])
    put(img, 2, 13, cream[0])
    put(img, 2, 14, cream[0])
    put(img, 2, 15, cream[0])
    put(img, 2, 16, cream[0])

    # Main body whorl + stepped spire whorls outline
    fill_ellipse(img, 13.0, 15.8, 10.6, 9.8, cream[0])
    fill_ellipse(img, 18.0, 11.8, 7.6, 6.8, cream[0])
    fill_ellipse(img, 22.5, 9.8, 5.2, 4.8, cream[0])
    fill_ellipse(img, 26.0, 8.2, 3.3, 3.0, cream[0])
    # Pointed shell apex at top-right (x=28..30, y=6..8)
    fill_rect(img, 28, 6, 29, 8, cream[0])
    put(img, 30, 7, cream[0])

    # Now fill each whorl from right (apex) to left (body whorl) so suture overlaps read crisply!
    # Apex tip fill
    put(img, 28, 7, cream[5])
    put(img, 29, 7, cream[3])

    # Whorl 3 fill (cx=26.0, cy=8.2)
    fill_ellipse(img, 25.8, 8.2, 2.3, 2.1, cream[4])
    put(img, 25, 7, cream[6])
    put(img, 26, 7, cream[5])
    put(img, 27, 9, cream[2])
    put(img, 26, 9, cream[2])

    # Suture groove separating Whorl 2 and Whorl 3
    for sy in range(6, 12):
        sx = 24 + (1 if sy > 8 else 0)
        if img.getpixel((sx, sy))[3] > 0:
            put(img, sx, sy, cream[1])

    # Whorl 2 fill (cx=22.5, cy=9.8)
    fill_ellipse(img, 22.2, 9.8, 4.2, 3.8, cream[4])
    fill_ellipse(img, 21.8, 8.5, 3.2, 2.2, cream[5])
    fill_ellipse(img, 21.5, 7.8, 2.2, 1.3, white[6])
    # Bottom-right shade on Whorl 2
    for y in range(11, 14):
        for x in range(21, 26):
            if img.getpixel((x, y)) in (cream[4], cream[5]):
                put(img, x, y, cream[2])

    # Deep spiral suture groove separating Whorl 1 and Whorl 2 (curving arc around x=20..22, y=6..14)
    suture_2 = [(20, 6), (21, 7), (22, 8), (22, 9), (22, 10), (22, 11), (21, 12), (20, 13)]
    for sx, sy in suture_2:
        put(img, sx, sy, cream[1])
        put(img, sx - 1, sy, cream[3])

    # Whorl 1 fill (upper spire dome: cx=18.0, cy=11.8)
    fill_ellipse(img, 17.8, 11.8, 6.5, 5.7, cream[4])
    fill_ellipse(img, 17.0, 9.5, 5.2, 3.4, cream[5])
    fill_ellipse(img, 16.5, 8.2, 3.8, 2.0, cream[6])
    fill_ellipse(img, 16.0, 7.6, 2.5, 1.2, white[6])
    # Axial nodules / whelk knobs along the shoulder of Whorl 1
    for kx, ky in [(15, 8), (17, 8), (19, 9)]:
        put(img, kx, ky, white[6])
        put(img, kx, ky + 1, cream[3])

    # Deep spiral suture groove separating Main Body Whorl and Whorl 1 (x=15..19, y=6..16)
    suture_1 = [(15, 6), (16, 7), (17, 8), (18, 9), (18, 10), (18, 11), (18, 12), (18, 13), (17, 14), (16, 15)]
    for sx, sy in suture_1:
        put(img, sx, sy, cream[1])

    # Main Body Whorl fill (cx=12.5, cy=15.5) - forms the high curved backrest & top spiral roof of the chair!
    fill_ellipse(img, 12.6, 15.6, 9.4, 8.6, cream[4])
    # Flared left siphonal wing fill
    fill_ellipse(img, 5.6, 15.8, 3.5, 4.1, cream[4])
    put(img, 2, 14, cream[5])
    put(img, 2, 15, cream[4])
    put(img, 3, 14, cream[6])

    # Top-left bright chalky lighting across upper dome of Main Body Whorl (top plane clearly visible y=6..14)
    fill_ellipse(img, 11.2, 11.0, 7.2, 4.2, cream[5])
    fill_ellipse(img, 10.5, 9.8, 5.6, 2.8, cream[6])
    fill_ellipse(img, 9.8, 9.0, 3.8, 1.6, white[6])

    # Sculpted radial whelk ribs & shoulder tubercles across the top plane of the body whorl
    ribs = [
        [(6, 10), (5, 12), (4, 14)],
        [(9, 8), (8, 10), (7, 12)],
        [(12, 7), (11, 9), (11, 11)],
        [(14, 8), (14, 10), (14, 12)],
    ]
    for rib in ribs:
        for rx, ry in rib:
            put(img, rx, ry, white[6])
            put(img, rx + 1, ry, cream[3])

    # Also draw the visible spiral volute coil on the top-right face so the spiral scroll is unmistakable!
    # Tight inner spiral curl centered around (23, 9)
    spiral_pts_dark = [
        (24, 9), (24, 10), (23, 11), (22, 11), (21, 10), (21, 8),
        (22, 7), (24, 7), (25, 8), (26, 9), (25, 11), (23, 12)
    ]
    for sx, sy in spiral_pts_dark:
        if img.getpixel((sx, sy))[3] > 0:
            put(img, sx, sy, cream[1])
    put(img, 23, 9, white[6])
    put(img, 22, 9, cream[6])
    put(img, 23, 8, cream[6])

    # Shade lower-right and under-belly of outer shell (y=20..25)
    for y in range(18, 26):
        for x in range(4, 24):
            c = img.getpixel((x, y))
            if c[3] > 0 and c != cream[0] and c not in wood and c not in cedar:
                if y >= 23 or x >= 20:
                    put(img, x, y, cream[2])
                elif y >= 21 or x >= 18:
                    put(img, x, y, cream[3])

    # 4. Broad Open Mouth (Shell Aperture) facing front-left in 3/4 view (x=5..20, y=12..24)
    # Unlike a narrow visor slit, this is a tall, generous, scalloped oval shell mouth opening
    # occupying y=12..24, lined with warm pearlescent nacre (kinari), cradling a thick plush blue seat!
    # Outer rolled lip around the shell mouth (thick chalky scalloped lip)
    fill_ellipse(img, 12.8, 18.2, 7.6, 5.8, cream[5])
    # Scalloped lip nodules along top arch of opening
    for lx, ly in [(7, 14), (9, 13), (12, 12), (15, 12), (18, 13), (20, 15)]:
        put(img, lx, ly, white[6])
        put(img, lx, ly - 1, cream[4])

    # Inner shell cavity (deep nacre interior inside upper hood above cushion: y=13..19)
    fill_ellipse(img, 12.8, 18.4, 6.6, 4.8, kinari[1])
    fill_ellipse(img, 13.0, 18.6, 6.0, 4.2, kinari[2])
    # Smooth pearlescent inner wall curving back on right side of cavity (x=15..18, y=14..18)
    fill_ellipse(img, 15.2, 16.5, 3.0, 2.3, kinari[3])
    put(img, 16, 16, kinari[4])
    put(img, 17, 16, kinari[4])
    # Deep shadow under the top overhang of the shell hood (y=13..15, x=8..16)
    for hx in range(8, 17):
        put(img, hx, 14, kinari[0])
    put(img, 7, 15, kinari[0])
    put(img, 8, 15, kinari[0])
    put(img, 9, 15, kinari[1])

    # 5. Plush Tufted Blue & Teal Seat Cushion tucked inside the open shell mouth (x=6..19, y=16..23)
    # 3/4 top-down cushion has a clearly visible quilted top seat plane (y=16..20) and plump front bolster (y=20..23)
    # Cushion dark outline
    fill_ellipse(img, 12.6, 19.8, 6.6, 3.5, blue[0])
    # Cushion main body fill in rich ocean blue + teal highlights
    fill_ellipse(img, 12.6, 19.6, 5.8, 2.8, blue[3])
    # Cushion top seating plane (y=17..19, lit from top-left)
    fill_ellipse(img, 12.2, 18.8, 5.2, 2.0, blue[4])
    fill_ellipse(img, 11.2, 18.4, 3.6, 1.3, teal[4])
    put(img, 9, 18, teal[5])
    put(img, 10, 18, teal[5])

    # Two diamond-tufted upholstery buttons on the seat top plane so it reads unmistakably as a soft cushion!
    # Button 1 at (10, 19), Button 2 at (14, 19)
    put(img, 10, 19, blue[1])
    put(img, 11, 19, blue[5])
    put(img, 10, 18, teal[4])
    put(img, 14, 19, blue[1])
    put(img, 15, 19, blue[4])
    put(img, 14, 18, blue[4])

    # Plump front cushion welt / piping seam & shaded front bolster (y=20..22)
    for cx in range(8, 18):
        put(img, cx, 20, teal[5] if cx < 13 else blue[4])   # bright piping cord along front edge of seat
        put(img, cx, 21, blue[2] if cx < 14 else blue[1])   # front bolster thickness
    for cx in range(9, 17):
        put(img, cx, 22, blue[1])

    # Rolled lower shell lip cradling beneath the front cushion bolster (y=22..24, x=7..19)
    for lx in range(7, 19):
        ly = 24 if 9 <= lx <= 16 else 23
        put(img, lx, ly, cream[4] if lx < 14 else cream[3])
        put(img, lx, ly + 1, cream[0])
    # Highlight on lower-left rolled shell curl (columella / siphonal lip curl)
    put(img, 6, 21, cream[5])
    put(img, 7, 22, kinari[4])
    put(img, 8, 23, kinari[4])
    put(img, 9, 24, cream[5])
    put(img, 10, 24, cream[5])

    return img


def validate_sprite(img, name, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != expected {expected_size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode {img.mode} != RGBA")
    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(f"{name}: invalid RGB {(r,g,b)} (#{r:02x}{g:02x}{b:02x}) at ({x},{y})")
    if opaque_count == 0:
        raise ValueError(f"{name}: image is completely empty")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = [
        ("fa-harbor-cabin-washstand", (32, 48), draw_washstand()),
        ("fa-harbor-whelk-chair", (32, 32), draw_whelk_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()