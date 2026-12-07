import sys
import os
from PIL import Image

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
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}

def set_px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)

def fill_rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, c)

def validate_and_save(img, out_path):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y})")
    img.save(out_path, "PNG")


def draw_prison_stocks():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    ST = PAL["steel"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow on floor under sled feet & center
    fill_rect(img, 2, 27, 45, 29, INK[1])
    fill_rect(img, 3, 29, 13, 30, INK[0])
    fill_rect(img, 34, 29, 44, 30, INK[0])
    fill_rect(img, 14, 27, 33, 28, INK[0])

    # 2. Rear extensions of sled feet (behind uprights, visible at y=16..21)
    for sx in (4, 38):
        fill_rect(img, sx, 16, sx + 5, 21, W[0])
        fill_rect(img, sx + 1, 17, sx + 4, 19, W[4])
        set_px(img, sx + 1, 17, W[5])

    # 3. Lower crossbeam stabilizing the uprights (y=21..25, x=9..38)
    fill_rect(img, 9, 21, 38, 25, W[0])
    fill_rect(img, 10, 22, 37, 22, W[4])  # visible top face of low crossbeam
    fill_rect(img, 10, 23, 37, 24, W[2])  # front face of low crossbeam

    # 4. Sled feet extending prominently toward the viewer (y=20..29)
    # Left sled foot (x=4..9) and Right sled foot (x=38..43)
    for sx in (4, 38):
        # Outline
        fill_rect(img, sx, 20, sx + 5, 29, W[0])
        # Visible top plane of sled foot extending forward (y=21..25)
        fill_rect(img, sx + 1, 21, sx + 4, 25, W[5])
        fill_rect(img, sx + 1, 21, sx + 2, 24, W[6])  # top-left highlight
        fill_rect(img, sx + 3, 22, sx + 4, 25, W[4])  # right side shade
        # Front edge bevel & front face of sled toe (y=26..28)
        fill_rect(img, sx + 1, 26, sx + 4, 26, W[4])
        fill_rect(img, sx + 1, 27, sx + 4, 27, W[3])
        fill_rect(img, sx + 1, 28, sx + 4, 28, W[2])
        # Iron reinforcement bracket on sled toe
        fill_rect(img, sx + 1, 25, sx + 4, 25, ST[2])
        set_px(img, sx + 2, 25, ST[4])

    # 5. Squat oak uprights (Left: x=5..10, Right: x=37..42, y=2..25)
    for ux in (5, 37):
        fill_rect(img, ux, 2, ux + 5, 25, W[0])
        # Top plane of upright post (y=3..5, 3 rows clearly visible from above)
        fill_rect(img, ux + 1, 3, ux + 4, 5, W[5])
        fill_rect(img, ux + 1, 3, ux + 3, 4, W[6])
        set_px(img, ux + 4, 5, W[4])
        # Front face of upright post (y=6..24)
        fill_rect(img, ux + 1, 6, ux + 4, 24, W[3])
        fill_rect(img, ux + 1, 6, ux + 2, 24, W[4])
        fill_rect(img, ux + 4, 6, ux + 4, 24, W[2])
        # Iron guide strap near top of post
        fill_rect(img, ux, 7, ux + 5, 8, ST[0])
        fill_rect(img, ux + 1, 7, ux + 4, 7, ST[3])
        set_px(img, ux + 1, 7, ST[5])

    # 6. Broad horizontal jaw beams (x=2..45, y=4..22)
    # Outer dark wood outline
    fill_rect(img, 2, 4, 45, 22, W[0])

    # Top plane of upper jaw beam (4 full rows seen from above: y=5..8)
    fill_rect(img, 3, 5, 44, 5, W[6])  # bright back/top-left lit edge
    fill_rect(img, 3, 6, 44, 7, W[5])  # broad flat top oak surface
    fill_rect(img, 3, 8, 44, 8, W[6])  # front bevel highlight of top plane

    # Wood grain texture across the top plane
    for gx in (7, 8, 16, 17, 24, 25, 31, 32, 40):
        set_px(img, gx, 6, W[4])
        set_px(img, gx + 1, 7, W[4])
    for gx in (11, 12, 20, 21, 35, 36):
        set_px(img, gx, 6, W[6])

    # Front face of upper jaw (y=9..14)
    fill_rect(img, 3, 9, 44, 11, W[4])
    fill_rect(img, 3, 12, 44, 14, W[3])
    # Subtle wood grain on upper jaw front
    for gx in (6, 7, 19, 20, 28, 29, 41, 42):
        set_px(img, gx, 10, W[5])
        set_px(img, gx, 13, W[2])

    # Horizontal seam / gap between upper and lower jaws (y=15)
    fill_rect(img, 2, 15, 45, 15, W[0])
    # Slight top lip on the lower jaw where it meets the seam (y=16)
    fill_rect(img, 3, 16, 44, 16, W[4])

    # Front face of lower jaw (y=17..21)
    fill_rect(img, 3, 17, 44, 19, W[3])
    fill_rect(img, 3, 20, 44, 21, W[2])
    # Right edge shading on jaws
    fill_rect(img, 43, 5, 44, 8, W[4])
    fill_rect(img, 43, 9, 44, 14, W[2])
    fill_rect(img, 43, 16, 44, 21, W[1])

    # 7. Holes on the front face (1 large center neck hole, 2 smaller wrist holes)
    # Center large neck hole (x=20..27, y=11..19)
    fill_rect(img, 20, 10, 27, 20, W[0])
    fill_rect(img, 21, 10, 26, 10, W[2])  # upper bevel
    fill_rect(img, 21, 11, 26, 19, DW[0])  # deep dark hole interior
    # Inner thickness of beam seen inside the bottom of the neck hole
    fill_rect(img, 21, 18, 26, 19, W[5])
    fill_rect(img, 22, 19, 25, 19, W[6])
    set_px(img, 20, 11, DW[0])
    set_px(img, 27, 11, DW[0])

    # Left and Right smaller wrist holes (Left: x=12..16, Right: x=31..35, y=12..18)
    for hx in (12, 31):
        fill_rect(img, hx, 12, hx + 4, 18, W[0])
        fill_rect(img, hx + 1, 13, hx + 3, 17, DW[0])
        # Bottom inner lip highlight inside wrist hole
        fill_rect(img, hx + 1, 17, hx + 3, 17, W[5])
        set_px(img, hx + 2, 12, W[2])

    # 8. Heavy iron hinge on the left end (x=2..6, y=5..20) & clasp lock on the right (x=41..45)
    # Left iron hinge straps wrapping over the top plane and down the front face
    fill_rect(img, 3, 5, 6, 8, ST[0])
    fill_rect(img, 4, 5, 5, 8, ST[4])
    set_px(img, 4, 5, ST[6])
    fill_rect(img, 3, 9, 6, 20, ST[0])
    fill_rect(img, 4, 10, 5, 14, ST[3])
    fill_rect(img, 4, 16, 5, 19, ST[2])
    # Hinge knuckle protruding at seam (y=14..16)
    fill_rect(img, 2, 14, 6, 16, ST[0])
    fill_rect(img, 3, 15, 5, 15, ST[5])
    set_px(img, 4, 11, ST[5])  # top rivet
    set_px(img, 4, 18, ST[4])  # bottom rivet

    # Right iron hasp / locking clasp (x=41..44, y=5..20)
    fill_rect(img, 41, 5, 44, 8, ST[0])
    fill_rect(img, 42, 5, 43, 8, ST[3])
    set_px(img, 42, 5, ST[5])
    fill_rect(img, 41, 9, 44, 20, ST[0])
    fill_rect(img, 42, 10, 43, 14, ST[3])
    fill_rect(img, 42, 16, 43, 19, ST[2])
    # Heavy iron padlock / pin at y=15..18
    fill_rect(img, 41, 14, 44, 18, ST[0])
    fill_rect(img, 42, 15, 43, 17, ST[4])
    set_px(img, 42, 15, ST[6])

    return img


def draw_boot_scraper():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ST = PAL["steel"]
    W = PAL["wood"]
    OR = PAL["orange"]
    SOIL = PAL["soil"]
    INK = PAL["ink"]

    # 1. Contact shadow beneath the iron footplate (y=15, x=1..14, and x=15 side)
    fill_rect(img, 1, 15, 14, 15, INK[0])
    fill_rect(img, 15, 4, 15, 14, INK[0])

    # 2. Black iron footplate with wooden block base filling the 16x16 tile (x=0..14, y=1..14)
    fill_rect(img, 0, 2, 14, 14, ST[0])  # Dark steel outer silhouette
    # Wooden mounting frame around the brush blocks (top & side wooden housing)
    fill_rect(img, 1, 2, 13, 11, W[0])
    fill_rect(img, 1, 2, 13, 2, W[5])   # Top wooden rear rim highlight
    fill_rect(img, 1, 3, 1, 10, W[4])   # Left wooden side rim
    fill_rect(img, 13, 3, 13, 10, W[2]) # Right wooden side rim

    # 3. Two thick dense blocks of rust-colored bristles facing each other
    # Left brush block: x=2..5, y=2..10
    # Right brush block: x=9..12, y=2..10
    for bx_start in (2, 9):
        # Top surface of bristles (y=2..7): rich textured pattern of orange/rust shades
        for y in range(2, 8):
            for x in range(bx_start, bx_start + 4):
                if (x + y) % 2 == 0:
                    c = OR[3] if y < 6 else OR[2]
                else:
                    c = OR[2] if y < 5 else OR[1]
                set_px(img, x, y, c)
        # Bright bristle tufts on top-left and inner scraping edge
        set_px(img, bx_start, 2, OR[4])
        set_px(img, bx_start + 2, 3, OR[4])
        set_px(img, bx_start + 1, 5, OR[4])
        set_px(img, bx_start + 3, 4, OR[4])
        # Inner bristle tips facing the central boot groove
        inner_x = 5 if bx_start == 2 else 9
        for y in range(3, 8):
            set_px(img, inner_x, y, OR[4] if y % 2 == 1 else OR[2])

        # Front face of bristle blocks (y=8..10) showing thickness above footplate
        for x in range(bx_start, bx_start + 4):
            set_px(img, x, 8, OR[2] if x % 2 == 0 else OR[1])
            set_px(img, x, 9, OR[1] if x % 2 == 0 else OR[0])
            set_px(img, x, 10, OR[0])

    # 4. Central muddy boot-width groove between the bristle blocks (x=6..8, y=2..11)
    fill_rect(img, 6, 2, 8, 11, SOIL[0])
    # Muddy floor & clods inside the groove
    fill_rect(img, 6, 3, 8, 10, SOIL[1])
    set_px(img, 7, 3, SOIL[2])
    set_px(img, 6, 4, SOIL[3])
    set_px(img, 7, 5, SOIL[2])
    set_px(img, 8, 6, SOIL[3])
    set_px(img, 6, 7, SOIL[2])
    set_px(img, 7, 8, SOIL[4])  # fresh mud clump scraped off a boot
    set_px(img, 8, 9, SOIL[2])
    set_px(img, 6, 10, SOIL[3])
    set_px(img, 7, 10, SOIL[2])

    # 5. Black iron footplate front apron & raised front scraping lip (y=11..14)
    # Recessed iron plate channel just behind the raised lip (y=11)
    fill_rect(img, 1, 11, 13, 11, ST[1])
    set_px(img, 6, 11, SOIL[1])
    set_px(img, 7, 11, SOIL[2])

    # Raised iron front scraper lip (y=12 is the gleaming top edge of the blade, y=13..14 is the front face)
    fill_rect(img, 1, 12, 13, 12, ST[4])  # Top edge of raised front lip
    fill_rect(img, 2, 12, 5, 12, ST[5])   # Specular highlight on left side of lip
    # Mud specks caught on the center of the iron scraper lip
    set_px(img, 6, 12, SOIL[3])
    set_px(img, 8, 12, SOIL[2])

    # Front vertical face of the iron footplate & lip (y=13..14)
    fill_rect(img, 1, 13, 13, 13, ST[2])
    fill_rect(img, 1, 14, 14, 14, ST[0])
    # Iron corner rivets on front face
    set_px(img, 2, 13, ST[4])
    set_px(img, 12, 13, ST[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-prison-stocks": draw_prison_stocks(),
        "fa-jailers-boot-scraper": draw_boot_scraper(),
    }

    for sprite_id, img in sprites.items():
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        validate_and_save(img, out_path)


if __name__ == "__main__":
    main()