import os
import sys
from PIL import Image

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp_colors in PALETTE.values():
    for c in ramp_colors:
        ALLOWED_RGB.add(hex_to_rgba(c)[:3])


def get_color(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def validate_image(img, name):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"Sprite '{name}' has non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Sprite '{name}' has disallowed RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_grid(w, h, grid_lines, legend):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    if len(grid_lines) != h:
        raise ValueError(f"Expected {h} rows, got {len(grid_lines)}")
    for y, row in enumerate(grid_lines):
        if len(row) != w:
            raise ValueError(
                f"Row {y} expected width {w}, got {len(row)}: '{row}'"
            )
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                ramp, idx = legend[ch]
                px[x, y] = get_color(ramp, idx)
    return img


def make_prayer_wheel():
    legend = {
        # Brass top knob & lotus accents (yellow ramp)
        "y": ("yellow", 0),
        "Y": ("yellow", 1),
        "b": ("yellow", 2),
        "B": ("yellow", 3),
        "g": ("yellow", 4),
        "G": ("yellow", 5),
        # Vermilion cylinder & raised lotus petals (red ramp)
        "r": ("red", 0),
        "R": ("red", 1),
        "m": ("red", 2),
        "v": ("red", 3),
        "V": ("red", 4),
        "h": ("red", 5),
        # Wooden axle (wood ramp)
        "w": ("wood", 0),
        "W": ("wood", 1),
        "a": ("wood", 2),
        "A": ("wood", 3),
        "l": ("wood", 4),
        "L": ("wood", 5),
        # Weighted stone/iron foot (stone ramp)
        "s": ("stone", 0),
        "S": ("stone", 1),
        "d": ("stone", 2),
        "D": ("stone", 3),
        "e": ("stone", 4),
        "E": ("stone", 5),
        # Contact shadow (ink ramp)
        "k": ("ink", 0),
        "K": ("ink", 1),
    }

    # 16x32 pixel grid for fa-prayer-wheel
    # Top 3/4 view:
    # - Rows 1-3: Brass top knob (y=1..3)
    # - Rows 3-9: Vermilion cylinder top face ellipse + brass lotus collar (30%+ of cylinder height)
    # - Rows 9-20: Cylinder front body with central brass mantra band and raised lotus petals around lower front
    # - Rows 20-23: Short wooden axle turning in the foot socket
    # - Rows 23-29: Weighted tiered stone/metal foot (3/4 top plane + front bevel)
    # - Rows 29-30: Opaque soft contact shadow
    grid = [
        "................",  # 0
        "......yyyy......",  # 1: Brass top knob finial
        ".....yGgbBy.....",  # 2: Brass knob highlight (top-left) & shade
        "....rrYbbYrr....",  # 3: Knob base & back edge of vermilion cylinder top
        "...rVvhhhhvVr...",  # 4: Top plane of vermilion cylinder (lit front-left)
        "..rVvvyyyyvvVr..",  # 5: Top plane with recessed brass ring
        "..rVvyBggByvVr..",  # 6: Top plane center around axle
        "..rVmvyyyyvmVr..",  # 7: Top plane front inner ring
        "...rRvvvvvvRr...",  # 8: Top plane front rim highlight
        "..ryBggggggByr..",  # 9: Upper brass lotus rim below top plane
        "..rVvvvmmvvvVr..",  # 10: Cylinder upper body
        "..ryBggbbBYYyr..",  # 11: Raised brass mantra band border
        "..rVhbBGgbBYRr..",  # 12: Embossed mantra scroll patterns on cylinder
        "..ryBggbbBYYyr..",  # 13: Lower mantra band border
        "..rVhvVrRvvmRr..",  # 14: Tips of raised lotus petals around front
        "..rVvvVhrVvmRr..",  # 15: Raised lotus petals (3 distinct vertical lobes)
        "..rRmrVvvRrmRr..",  # 16: Raised lotus petal bellies catching top-left light
        "..rVvrVvvRrvRr..",  # 17: Overlapping lower petal ridges
        "...rRrmvvmrRr...",  # 18: Base of raised lotus petals
        "...ryBgbBYYyr...",  # 19: Bottom brass collar of cylinder
        ".....wLAaWw.....",  # 20: Short wooden axle emerging from cylinder
        ".....wLaaWw.....",  # 21: Wooden axle shaft
        "....swLaaWws....",  # 22: Wooden axle seated in weighted foot collar
        "...sEedwWddSs...",  # 23: Weighted foot upper 3/4 top plane
        "..sEeeddddDdSs..",  # 24: Weighted foot wide top face (lit left, shaded right)
        "..sEddDDDDddSs..",  # 25: Weighted foot top front bevel edge
        "..sDdddsSDddSs..",  # 26: Weighted foot heavy vertical front face with carved relief
        "..sSdDdssddSSs..",  # 27: Weighted foot lower front face
        "..ksSSSSSSSSsk..",  # 28: Weighted foot bottom outline & side shadow
        "..kKkkkkkkkkKk..",  # 29: Contact shadow under weighted foot
        "...kkkkkkkkkk...",  # 30: Soft contact shadow taper
        "................",  # 31
    ]
    return draw_grid(16, 32, grid, legend)


def make_kneeling_cushion():
    legend = {
        # Plump moss-green cushion (moss ramp)
        "m": ("moss", 0),  # Darkest outline
        "M": ("moss", 1),  # Deep shadow / bottom fold
        "g": ("moss", 2),  # Mid-dark shade (right/front)
        "G": ("moss", 3),  # Main moss-green body
        "l": ("moss", 4),  # Upper-left plump highlight
        "L": ("moss", 5),  # Brightest crown specular
        # Gold tuft at center (yellow ramp)
        "y": ("yellow", 0),  # Gold outline/crevice
        "Y": ("yellow", 2),  # Gold shade
        "o": ("yellow", 4),  # Bright gold tuft
        "O": ("yellow", 5),  # Gold tuft highlight
        # Pale cord following lotus-leaf front edge (cream ramp)
        "c": ("cream", 1),  # Cord dark outline/shadow
        "C": ("cream", 3),  # Cord mid-tone
        "p": ("cream", 5),  # Pale cord lit section
        "P": ("cream", 6),  # Pale cord bright highlight
        # Contact shadow (ink ramp)
        "k": ("ink", 0),
        "K": ("ink", 1),
    }

    # 16x16 pixel grid for fa-kneeling-cushion
    # Top 3/4 view:
    # - Rows 1-8: Broad plump moss-green top plane (~50% of sprite height) with radial quilting
    #   and a single gold tuft (rows 4-6) nestled in a central dimple.
    # - Rows 8-10: Pale cord following the 3-lobed lotus-leaf front edge (left lobe, center lobe, right lobe).
    # - Rows 9-13: Plump front face curving under the 3 lotus lobes with rich moss shading.
    # - Rows 13-14: Contact shadow beneath the scalloped lotus base.
    grid = [
        "................",  # 0
        "....mmmmmmmm....",  # 1: Back outline of plump cushion
        "..mmLlGGGGggmm..",  # 2: Upper top plane (top-left highlight)
        ".mLLllGgmGGgggm.",  # 3: Plump top plane with subtle tuft crease
        ".mLllGyoOyGGggm.",  # 4: Top plane + single gold tuft top at center
        ".mLlGGyOoYGGggm.",  # 5: Single gold tuft center in dimple
        ".mllGGGyyGGGggm.",  # 6: Tuft base & radiating lotus-leaf creases
        ".mGGGGgGggGGggm.",  # 7: Front area of top plane before scalloped rim
        ".mPppCmGGCgCccm.",  # 8: Outer left & right lotus lobes edged with pale cord
        ".mGggPppppCggMm.",  # 9: Center lotus-leaf lobe cord dipping forward + side front faces
        ".mMGgGGGGggGMMm.",  # 10: Plump front cushion volume under the lotus cord
        ".mmMmgGGGGgmMmm.",  # 11: Scalloped front face showing 3 plump lobes
        "..kmmMMMMMMmmk..",  # 12: Bottom outline of side lobes & center lobe base
        "..kKkkkkkkkkKk..",  # 13: Opaque contact shadow following lotus-leaf lobes
        "....kkkkkkkk....",  # 14: Center lobe contact shadow
        "................",  # 15
    ]
    return draw_grid(16, 16, grid, legend)


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-prayer-wheel": make_prayer_wheel(),
        "fa-kneeling-cushion": make_kneeling_cushion(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()