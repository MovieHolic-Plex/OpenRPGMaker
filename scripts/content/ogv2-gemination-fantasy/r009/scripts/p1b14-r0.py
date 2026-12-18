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


PALETTE = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for shades in PALETTE.values() for c in shades}


def put_rect(img, x0, y0, x1, y1, color):
    px = img.load()
    w, h = img.size
    for y in range(max(0, y0), min(h, y1 + 1)):
        for x in range(max(0, x0), min(w, x1 + 1)):
            px[x, y] = color


def put_pixels(img, coords, color):
    px = img.load()
    w, h = img.size
    for x, y in coords:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = color


def validate_sprite(img, name, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_boot_scraper():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    wd = PALETTE["wood"]
    cw = PALETTE["cedar"]
    kr = PALETTE["kuro"]
    rd = PALETTE["red"]
    sw = PALETTE["coolwhite"]
    sh = PALETTE["pavement"]

    # Contact shadow underneath and slightly right
    put_rect(img, 2, 14, 14, 14, sh[0])
    put_pixels(img, [(15, 13), (3, 15), (4, 15), (12, 15), (13, 15)], sh[1])

    # Oak base - 3/4 top-down slab (y=7..13, x=1..14)
    # Outer wood outline
    put_rect(img, 1, 7, 14, 13, wd[0])

    # Oak top visible strip & center boot slot (x=6..9)
    # Left & right oak mounts under bristle blocks
    put_rect(img, 2, 8, 5, 10, wd[5])
    put_rect(img, 10, 8, 13, 10, wd[4])
    # Center oak slot floor (visible top plane between bristle blocks)
    put_rect(img, 6, 7, 9, 7, wd[1])  # back rim of slot
    put_rect(img, 6, 8, 9, 10, wd[4])  # recessed oak slot floor
    put_pixels(img, [(6, 8), (6, 9), (6, 10)], wd[2])  # cast shadow from left bristles
    put_pixels(img, [(7, 8), (8, 9)], wd[5])  # oak grain highlight in slot
    put_pixels(img, [(8, 8), (9, 10)], cw[4])  # warm oak grain
    # Snow/slush flecks in the slot
    put_pixels(img, [(7, 9), (8, 10)], sw[3])

    # Red-painted front edge of the oak base (y=11..13)
    # Left & right oak bevel corners at y=11
    put_rect(img, 2, 11, 13, 11, rd[4])  # top highlight of red painted front edge
    put_pixels(img, [(2, 11), (3, 11), (4, 11)], rd[5])  # top-left light catch
    put_rect(img, 2, 12, 13, 12, rd[3])  # mid red front face
    put_pixels(img, [(11, 12), (12, 12), (13, 12)], rd[2])  # right side shade
    put_rect(img, 1, 13, 14, 13, rd[0])  # red material dark bottom outline
    put_pixels(img, [(1, 11), (1, 12)], rd[1])  # left red edge outline
    put_pixels(img, [(14, 11), (14, 12)], rd[0])  # right red edge outline
    # Subtle notch dip at center front edge for boot clearance
    put_pixels(img, [(7, 11), (8, 11)], wd[5])
    put_pixels(img, [(7, 12), (8, 12)], rd[4])

    # Left wooden backing strip (x=1, y=3..10) holding left bristles
    put_rect(img, 1, 3, 2, 10, wd[0])
    put_pixels(img, [(1, 3), (2, 3)], cw[5])  # top of wood side rail
    put_pixels(img, [(1, 4), (1, 5), (1, 6)], wd[5])
    put_pixels(img, [(1, 7), (1, 8), (1, 9)], wd[4])

    # Right wooden backing strip (x=13..14, y=3..10) holding right bristles
    put_rect(img, 13, 3, 14, 10, wd[0])
    put_pixels(img, [(13, 3), (14, 3)], wd[5])  # top of right wood rail
    put_pixels(img, [(14, 4), (14, 5), (14, 6)], wd[3])
    put_pixels(img, [(14, 7), (14, 8), (14, 9)], wd[2])

    # Left thick black bristle block (x=2..6, y=2..10) facing right into slot
    # Outline in kuro[0]
    put_rect(img, 2, 2, 6, 10, kr[0])
    # Top plane of left bristle block (y=3..5, x=3..5) - ~35% height
    put_rect(img, 2, 3, 5, 5, kr[2])
    # Bristle tuft texture on top & inner face
    put_pixels(img, [(2, 3), (4, 3), (3, 4), (5, 4), (2, 5), (4, 5)], kr[3])
    put_pixels(img, [(3, 3)], kr[4])
    # Front & inner bristle face (y=6..9, x=2..6)
    put_rect(img, 2, 6, 5, 9, kr[1])
    # Horizontal bristle rows projecting toward center slot (x=6)
    put_pixels(img, [(6, 4), (6, 6), (6, 8)], kr[2])
    put_pixels(img, [(6, 5), (6, 7), (6, 9)], kr[0])
    put_pixels(img, [(3, 6), (5, 7), (2, 8), (4, 9)], kr[2])
    put_pixels(img, [(2, 6), (4, 6)], kr[3])  # front-left ridge catch

    # Right thick black bristle block (x=9..13, y=2..10) facing left into slot
    put_rect(img, 9, 2, 13, 10, kr[0])
    # Top plane of right bristle block (y=3..5, x=10..13)
    put_rect(img, 10, 3, 13, 5, kr[2])
    put_pixels(img, [(10, 3), (12, 3), (11, 4), (13, 4), (10, 5), (12, 5)], kr[3])
    # Front & inner bristle face (y=6..9) - shaded slightly darker on right
    put_rect(img, 10, 6, 13, 9, kr[1])
    put_pixels(img, [(12, 7), (13, 7), (12, 8), (13, 8), (13, 9)], kr[0])
    # Inner bristles projecting left into slot (x=9)
    put_pixels(img, [(9, 4), (9, 6), (9, 8)], kr[3])  # catches top-left light!
    put_pixels(img, [(9, 5), (9, 7), (9, 9)], kr[1])
    put_pixels(img, [(10, 6), (11, 7), (10, 8)], kr[2])

    # Snow caught on top of both bristle blocks (coolwhite ramp, outlined/shaded cleanly)
    # Left snow clump on top-left of left bristles
    put_pixels(img, [(2, 2), (3, 2), (4, 2)], sw[1])  # snow dark top/back edge
    put_pixels(img, [(2, 3), (3, 3)], sw[5])  # bright snow highlight
    put_pixels(img, [(4, 3), (3, 4)], sw[4])
    put_pixels(img, [(5, 3), (2, 4)], sw[2])  # snow shadow transition into bristles

    # Right snow clump caught on right bristles
    put_pixels(img, [(11, 2), (12, 2)], sw[1])
    put_pixels(img, [(10, 3), (11, 3)], sw[5])
    put_pixels(img, [(12, 3), (11, 4)], sw[4])
    put_pixels(img, [(10, 4), (12, 4)], sw[2])

    return img


def draw_fur_lined_boots():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    rs = PALETTE["brick"]      # russet leather ramp (7 shades)
    cr = PALETTE["cream"]      # cream fur cuffs (7 shades)
    dk = PALETTE["darkwood"]   # dark boot interior & heavy rubber soles
    sh = PALETTE["pavement"]   # ground contact shadow

    # Ground contact shadow under heels and upturned toes
    put_rect(img, 1, 14, 14, 14, sh[1])
    put_rect(img, 2, 14, 13, 14, sh[0])
    put_pixels(img, [(3, 15), (4, 15), (5, 15), (10, 15), (11, 15), (12, 15)], sh[1])

    # --- LEFT BOOT (x=0..7, heel at x=6..7, broad upturned toe pointing left x=0..3) ---
    # Leather shaft & vamp silhouette outline (brick[0])
    put_rect(img, 3, 5, 7, 12, rs[0])
    put_rect(img, 1, 8, 6, 12, rs[0])
    put_pixels(img, [(0, 9), (0, 10), (0, 11), (2, 7)], rs[0])

    # Russet leather body fill
    # Shaft (x=4..6, y=6..9)
    put_rect(img, 4, 6, 6, 9, rs[4])
    put_pixels(img, [(4, 6), (4, 7), (4, 8)], rs[5])  # left-lit shaft highlight
    put_pixels(img, [(6, 7), (6, 8), (6, 9), (6, 10), (6, 11)], rs[2])  # inner heel shade

    # Broad upturned toe & vamp (x=1..5, y=8..11)
    # Top plane of left toe box (clearly visible 3/4 top-down, upturned at x=1..2)
    put_pixels(img, [(1, 8), (2, 8), (3, 8)], rs[6])  # bright top-left highlight on upturned toe
    put_pixels(img, [(1, 9), (2, 9), (3, 9), (4, 9)], rs[5])  # top plane of vamp
    put_pixels(img, [(0, 9)], rs[3])  # upturned tip rim
    # Front face of left boot vamp & heel (y=10..11)
    put_pixels(img, [(1, 10), (2, 10), (3, 10), (4, 10), (5, 10)], rs[4])
    put_pixels(img, [(1, 11), (2, 11)], rs[3])
    put_pixels(img, [(3, 11), (4, 11), (5, 11)], rs[2])
    # Ankle seam / stitching detail
    put_pixels(img, [(5, 8), (5, 9)], rs[3])

    # Thick winter lug sole on left boot (darkwood ramp)
    put_pixels(img, [(0, 11), (1, 12), (2, 12)], dk[2])  # upturned toe bumper
    put_pixels(img, [(1, 13), (2, 13), (3, 13), (4, 13), (5, 13), (6, 13), (7, 13)], dk[0])
    put_pixels(img, [(3, 12), (4, 12), (5, 12), (6, 12)], dk[1])
    put_pixels(img, [(2, 13), (5, 13)], dk[2])  # sole tread notches

    # Left boot puffy cream fur cuff (x=2..7, y=1..6) surrounding dark opening
    # Fur cuff outline (cream[0])
    put_rect(img, 3, 1, 6, 1, cr[0])
    put_rect(img, 2, 2, 7, 5, cr[0])
    put_pixels(img, [(3, 6), (4, 6), (5, 6), (6, 6)], cr[0])
    # Fluffy fur top ring & puffy front cuff
    put_pixels(img, [(3, 2), (4, 2), (5, 2)], cr[6])  # back-top rim lit from top-left
    put_pixels(img, [(6, 2)], cr[4])
    put_pixels(img, [(2, 3), (2, 4)], cr[5])  # fluffy left edge
    put_pixels(img, [(7, 3), (7, 4)], cr[2])  # shaded inner cuff edge
    # Dark boot opening visible in 3/4 top-down (x=4..5, y=3; x=3..6 detail)
    put_pixels(img, [(4, 3), (5, 3)], dk[0])  # deep dark interior opening
    put_pixels(img, [(3, 3)], dk[2])  # inner wall of opening
    put_pixels(img, [(6, 3)], dk[1])
    # Front rim of cream fur cuff (y=4..5) wrapping in front of opening
    put_pixels(img, [(3, 4), (4, 4)], cr[6])  # bright puffy fur highlight
    put_pixels(img, [(5, 4)], cr[5])
    put_pixels(img, [(6, 4)], cr[4])
    put_pixels(img, [(3, 5), (4, 5)], cr[4])  # lower texture of fur cuff
    put_pixels(img, [(5, 5)], cr[3])
    put_pixels(img, [(6, 5)], cr[2])

    # --- RIGHT BOOT (x=8..15, heel at x=8..9, broad upturned toe pointing right x=12..15) ---
    # Leather shaft & vamp silhouette outline (brick[0])
    put_rect(img, 8, 5, 12, 12, rs[0])
    put_rect(img, 9, 8, 14, 12, rs[0])
    put_pixels(img, [(15, 9), (15, 10), (15, 11), (13, 7)], rs[0])

    # Russet leather body fill
    # Shaft (x=9..11, y=6..9) - heels touch/stand adjacent at x=7 & x=8
    put_rect(img, 9, 6, 11, 9, rs[3])
    put_pixels(img, [(9, 6), (9, 7), (9, 8)], rs[5])  # top-left light hitting left side of right shaft!
    put_pixels(img, [(10, 6), (10, 7)], rs[4])
    put_pixels(img, [(11, 7), (11, 8), (11, 9)], rs[2])  # right side of shaft shaded

    # Broad upturned toe & vamp pointing right (x=10..14, y=8..11)
    # Top plane of right toe box
    put_pixels(img, [(12, 8), (13, 8)], rs[5])  # top of upturned right toe
    put_pixels(img, [(14, 8)], rs[4])
    put_pixels(img, [(11, 9), (12, 9), (13, 9)], rs[4])  # top vamp plane
    put_pixels(img, [(14, 9)], rs[3])
    # Front & right-shaded face of right boot (y=10..11)
    put_pixels(img, [(9, 10), (10, 10)], rs[3])
    put_pixels(img, [(11, 10), (12, 10), (13, 10)], rs[2])
    put_pixels(img, [(14, 10)], rs[1])
    put_pixels(img, [(9, 11), (10, 11)], rs[2])
    put_pixels(img, [(11, 11), (12, 11), (13, 11)], rs[1])
    # Ankle crease
    put_pixels(img, [(10, 8), (10, 9)], rs[3])

    # Thick winter lug sole on right boot (darkwood ramp)
    put_pixels(img, [(15, 11), (14, 12), (13, 12)], dk[1])  # upturned right toe bumper
    put_pixels(img, [(8, 13), (9, 13), (10, 13), (11, 13), (12, 13), (13, 13), (14, 13)], dk[0])
    put_pixels(img, [(9, 12), (10, 12), (11, 12), (12, 12)], dk[1])
    put_pixels(img, [(10, 13), (13, 13)], dk[2])

    # Right boot puffy cream fur cuff (x=8..13, y=1..6) surrounding dark opening
    put_rect(img, 9, 1, 12, 1, cr[0])
    put_rect(img, 8, 2, 13, 5, cr[0])
    put_pixels(img, [(9, 6), (10, 6), (11, 6), (12, 6)], cr[0])
    # Fluffy fur top ring & front cuff
    put_pixels(img, [(9, 2), (10, 2)], cr[6])  # top-left highlight
    put_pixels(img, [(11, 2), (12, 2)], cr[4])
    put_pixels(img, [(8, 3), (8, 4)], cr[5])  # left side of right cuff catches light
    put_pixels(img, [(13, 3), (13, 4)], cr[2])  # right outer edge shaded
    # Dark boot opening (x=10..11, y=3)
    put_pixels(img, [(10, 3), (11, 3)], dk[0])
    put_pixels(img, [(9, 3)], dk[1])
    put_pixels(img, [(12, 3)], dk[2])
    # Front rim of cream fur cuff (y=4..5)
    put_pixels(img, [(9, 4), (10, 4)], cr[6])
    put_pixels(img, [(11, 4)], cr[4])
    put_pixels(img, [(12, 4)], cr[3])
    put_pixels(img, [(9, 5)], cr[4])
    put_pixels(img, [(10, 5), (11, 5)], cr[3])
    put_pixels(img, [(12, 5)], cr[2])

    return img


def draw_single_curling_stone(img, cx, cy):
    """
    Draws one squat granite curling stone in 3/4 top-down view.
    cx, cy is top-left bounding anchor of a 14x12 stone body (+ handle rising 1px above).
    Width = 14px (x: cx..cx+13), Stone body height = 11px (y: cy+1..cy+11), Handle rises to cy.
    """
    gr = PALETTE["ibushi"]     # polished gray granite (8 shades: 0 dark -> 7 bright)
    bd = PALETTE["concrete"]   # pale striking band across belly (7 shades)
    rd = PALETTE["red"]        # thick red top handle (6 shades)
    ice = PALETTE["tile"]      # cool ice contact shadow (7 shades)

    # Soft cool contact shadow on the ice (offset bottom-right)
    put_rect(img, cx + 2, cy + 11, cx + 12, cy + 11, ice[1])
    put_rect(img, cx + 3, cy + 12, cx + 11, cy + 12, ice[2])
    put_pixels(img, [(cx + 12, cy + 12), (cx + 13, cy + 10), (cx + 13, cy + 11)], ice[2])
    put_pixels(img, [(cx + 4, cy + 12), (cx + 5, cy + 12), (cx + 9, cy + 12), (cx + 10, cy + 12)], ice[1])

    # Squat rounded granite silhouette (14px wide x 11px tall: y = cy+1 .. cy+11)
    # Row widths for smooth circular squat stone in 3/4 perspective:
    row_spans = [
        (cy + 1, 4, 9),    # 6px top arc
        (cy + 2, 2, 11),   # 10px upper shoulder
        (cy + 3, 1, 12),   # 12px top plane / upper bevel
        (cy + 4, 1, 12),   # 12px top plane front rim
        (cy + 5, 0, 13),   # 14px upper polished granite shoulder
        (cy + 6, 0, 13),   # 14px pale belly striking band (row 1)
        (cy + 7, 0, 13),   # 14px pale belly striking band (row 2)
        (cy + 8, 0, 13),   # 14px lower polished granite belly
        (cy + 9, 1, 12),   # 12px lower granite taper
        (cy + 10, 2, 11),  # 10px bottom rim
        (cy + 11, 4, 9),   # 6px base contact edge
    ]

    # 1. Fill outline with darkest granite shade (ibushi[0])
    for y, x0, x1 in row_spans:
        put_rect(img, cx + x0, y, cx + x1, y, gr[0])

    # 2. Top polished granite dome/plane (y = cy+2 .. cy+5, ~36% of height)
    # Lit from top-left, curved specular sheen
    put_rect(img, cx + 3, cy + 2, cx + 7, cy + 2, gr[6])
    put_rect(img, cx + 8, cy + 2, cx + 10, cy + 2, gr[5])

    put_rect(img, cx + 2, cy + 3, cx + 6, cy + 3, gr[6])
    put_rect(img, cx + 7, cy + 3, cx + 9, cy + 3, gr[5])
    put_rect(img, cx + 10, cy + 3, cx + 11, cy + 3, gr[4])
    # Specular polished highlight on top-left shoulder
    put_pixels(img, [(cx + 3, cy + 2), (cx + 4, cy + 2), (cx + 2, cy + 3), (cx + 3, cy + 3)], gr[7])

    put_rect(img, cx + 2, cy + 4, cx + 5, cy + 4, gr[6])
    put_rect(img, cx + 6, cy + 4, cx + 9, cy + 4, gr[5])
    put_rect(img, cx + 10, cy + 4, cx + 11, cy + 4, gr[3])

    # Upper granite bevel above striking band (cy+5)
    put_rect(img, cx + 1, cy + 5, cx + 4, cy + 5, gr[5])
    put_pixels(img, [(cx + 2, cy + 5), (cx + 3, cy + 5)], gr[6])
    put_rect(img, cx + 5, cy + 5, cx + 9, cy + 5, gr[4])
    put_rect(img, cx + 10, cy + 5, cx + 12, cy + 5, gr[2])

    # 3. Pale textured striking band across the belly (cy+6 .. cy+7, concrete ramp)
    # Outlined on its far left/right edges with concrete[0]
    put_pixels(img, [(cx + 0, cy + 6), (cx + 0, cy + 7), (cx + 13, cy + 6), (cx + 13, cy + 7)], bd[0])
    # Upper row of pale band (cy+6) - curves slightly at ends for 3D cylinder feel
    put_pixels(img, [(cx + 1, cy + 6)], gr[4])  # curved wrap at far left
    put_pixels(img, [(cx + 12, cy + 6)], gr[2])  # curved wrap at far right
    put_pixels(img, [(cx + 2, cy + 6), (cx + 3, cy + 6), (cx + 4, cy + 6)], bd[6])  # bright pale left
    put_pixels(img, [(cx + 5, cy + 6), (cx + 6, cy + 6), (cx + 7, cy + 6), (cx + 8, cy + 6)], bd[5])
    put_pixels(img, [(cx + 9, cy + 6), (cx + 10, cy + 6)], bd[4])
    put_pixels(img, [(cx + 11, cy + 6)], bd[3])

    # Lower row of pale band (cy+7)
    put_pixels(img, [(cx + 1, cy + 7), (cx + 2, cy + 7)], bd[5])
    put_pixels(img, [(cx + 3, cy + 7), (cx + 4, cy + 7), (cx + 5, cy + 7)], bd[6])
    put_pixels(img, [(cx + 6, cy + 7), (cx + 7, cy + 7), (cx + 8, cy + 7)], bd[5])
    put_pixels(img, [(cx + 9, cy + 7), (cx + 10, cy + 7)], bd[4])
    put_pixels(img, [(cx + 11, cy + 7), (cx + 12, cy + 7)], bd[2])

    # 4. Lower polished gray belly below pale band (cy+8 .. cy+10)
    put_pixels(img, [(cx + 1, cy + 8), (cx + 2, cy + 8)], gr[3])
    put_pixels(img, [(cx + 3, cy + 8), (cx + 4, cy + 8), (cx + 5, cy + 8)], gr[4])  # reflected ice sheen
    put_pixels(img, [(cx + 6, cy + 8), (cx + 7, cy + 8), (cx + 8, cy + 8)], gr[3])
    put_pixels(img, [(cx + 9, cy + 8), (cx + 10, cy + 8)], gr[2])
    put_pixels(img, [(cx + 11, cy + 8), (cx + 12, cy + 8)], gr[1])

    put_pixels(img, [(cx + 2, cy + 9), (cx + 3, cy + 9)], gr[2])
    put_pixels(img, [(cx + 4, cy + 9), (cx + 5, cy + 9), (cx + 6, cy + 9)], gr[3])
    put_pixels(img, [(cx + 7, cy + 9), (cx + 8, cy + 9), (cx + 9, cy + 9)], gr[2])
    put_pixels(img, [(cx + 10, cy + 9), (cx + 11, cy + 9)], gr[1])

    put_rect(img, cx + 3, cy + 10, cx + 6, cy + 10, gr[1])
    put_rect(img, cx + 7, cy + 10, cx + 10, cy + 10, gr[0])

    # 5. Circular recessed red disc / collar & thick red top handle
    # Red collar plate sitting centered on top plane (x: cx+4..cx+9, y: cy+2..cy+4)
    put_pixels(img, [(cx + 4, cy + 3), (cx + 9, cy + 3)], rd[0])
    put_rect(img, cx + 5, cy + 4, cx + 8, cy + 4, rd[0])  # collar front dark edge
    put_pixels(img, [(cx + 5, cy + 3), (cx + 6, cy + 3)], rd[2])
    put_pixels(img, [(cx + 7, cy + 3), (cx + 8, cy + 3)], rd[1])

    # Thick red gooseneck handle rising at back/left and extending forward-right
    # Outline in red[0]
    put_rect(img, cx + 4, cy + 0, cx + 9, cy + 2, rd[0])
    put_pixels(img, [(cx + 3, cy + 1), (cx + 3, cy + 2)], rd[0])
    # Handle top bar (cy+1, x: cx+4..cx+8) - thick and bright
    put_pixels(img, [(cx + 4, cy + 1), (cx + 5, cy + 1)], rd[5])  # top-left bright highlight
    put_pixels(img, [(cx + 6, cy + 1), (cx + 7, cy + 1)], rd[4])
    put_pixels(img, [(cx + 8, cy + 1)], rd[3])
    # Handle neck post & grip front side (cy+2)
    put_pixels(img, [(cx + 4, cy + 2)], rd[4])  # vertical neck post on left
    put_pixels(img, [(cx + 5, cy + 2), (cx + 6, cy + 2)], rd[3])  # underside/side of thick grip
    put_pixels(img, [(cx + 7, cy + 2), (cx + 8, cy + 2)], rd[2])  # tip of handle shaded
    # Tiny granite gap peeking under open handle tip so it reads unmistakably as a handle!
    put_pixels(img, [(cx + 7, cy + 3), (cx + 8, cy + 3)], gr[2])


def draw_curling_stones():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ice = PALETTE["glass"]
    cw = PALETTE["coolwhite"]

    # Subtle frosty ice scuff / pebble marks around the two offset stones (opaque pixels only)
    put_pixels(img, [(1, 9), (2, 10), (15, 3), (16, 3)], cw[3])
    put_pixels(img, [(14, 13), (15, 13), (30, 12)], ice[5])

    # Back-left granite curling stone (x=1..14, y=0..12)
    draw_single_curling_stone(img, 1, 0)

    # Front-right offset granite curling stone (x=16..29, y=3..15)
    draw_single_curling_stone(img, 16, 3)

    # Slightly vary the front-right stone's handle orientation (pointing top-left toward the other stone)
    rd = PALETTE["red"]
    gr = PALETTE["ibushi"]
    cx, cy = 16, 3
    # Repaint top handle area on stone 2 so handle neck is on right and grip points left
    put_rect(img, cx + 3, cy + 0, cx + 10, cy + 0, (0, 0, 0, 0))
    put_rect(img, cx + 4, cy + 1, cx + 9, cy + 1, gr[0])
    put_rect(img, cx + 3, cy + 2, cx + 10, cy + 2, gr[5])
    put_pixels(img, [(cx + 3, cy + 2), (cx + 4, cy + 2)], gr[7])
    put_rect(img, cx + 3, cy + 3, cx + 10, cy + 3, gr[5])
    put_rect(img, cx + 4, cy + 4, cx + 9, cy + 4, gr[5])

    # Collar base
    put_rect(img, cx + 5, cy + 4, cx + 8, cy + 4, rd[0])
    put_pixels(img, [(cx + 4, cy + 3), (cx + 9, cy + 3)], rd[0])
    # Thick red handle gripping from right post (cx+8) toward left tip (cx+4)
    put_rect(img, cx + 4, cy + 0, cx + 9, cy + 2, rd[0])
    put_pixels(img, [(cx + 10, cy + 1), (cx + 10, cy + 2)], rd[0])
    put_pixels(img, [(cx + 5, cy + 1), (cx + 6, cy + 1)], rd[5])
    put_pixels(img, [(cx + 7, cy + 1), (cx + 8, cy + 1)], rd[4])
    put_pixels(img, [(cx + 9, cy + 1)], rd[3])
    put_pixels(img, [(cx + 5, cy + 2), (cx + 6, cy + 2)], rd[3])
    put_pixels(img, [(cx + 7, cy + 2), (cx + 8, cy + 2)], rd[2])
    put_pixels(img, [(cx + 9, cy + 2)], rd[2])
    # Gap under open left tip of handle + red post on right
    put_pixels(img, [(cx + 5, cy + 3), (cx + 6, cy + 3)], gr[3])
    put_pixels(img, [(cx + 7, cy + 3), (cx + 8, cy + 3)], rd[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-winter-boot-scraper", (16, 16), draw_boot_scraper()),
        ("fa-fur-lined-boot-pair", (16, 16), draw_fur_lined_boots()),
        ("fa-curling-stones", (32, 16), draw_curling_stones()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()