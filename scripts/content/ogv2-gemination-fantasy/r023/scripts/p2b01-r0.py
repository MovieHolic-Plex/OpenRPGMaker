import os
import sys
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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {hex_to_rgba(c)[:3] for ramp in PALETTE.values() for c in ramp}


def get_color(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def render_grid(grid: list[str], legend: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != expected {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = legend[ch]
    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: Image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: Image size {img.size} != expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_wedge_prism() -> Image.Image:
    # 16x16 honey-colored calcite rhomb resting on broad face, sharply slanted ends,
    # top-left lighting, top plane ~35% of height, pale cleavage line across front face.
    legend = {
        "o": get_color("yellow", 0),  # darkest honey outline (#4a3020)
        "1": get_color("yellow", 1),  # deep amber right slanted face (#7a5420)
        "2": get_color("yellow", 2),  # warm honey lower front shade (#aa8024)
        "3": get_color("yellow", 3),  # bright honey mid front (#d4ac38)
        "4": get_color("yellow", 4),  # glowing top plane (#ecd060)
        "5": get_color("yellow", 5),  # pale specular & cleavage line (#f8eca0)
        "6": get_color("cream", 6),   # crisp pale cleavage highlight (#faf3dc)
        "g": get_color("orange", 4),  # rich warm honey internal refraction (#e8a448)
        "d": get_color("orange", 2),  # deep internal amber refraction (#a85420)
        "s": get_color("ink", 0),     # soft opaque contact shadow (#1a1226)
        "z": get_color("stone", 0),   # outer contact shadow (#2b203f)
    }
    grid = [
        "................",
        "................",
        "....oooooooooo..",
        "...o5554444441o.",
        "..o55444444431o.",
        ".o544444444312o.",
        ".o5555555553o1o.",
        ".o3336533g32o1o.",
        ".o33g365g22do2o.",
        ".o3g333652dd1oo.",
        ".o223g2265d2ooz.",
        ".o2222d2252oozs.",
        "..oooooooooozss.",
        "..zssssssssssz..",
        "................",
        "................",
    ]
    return render_grid(grid, legend)


def draw_mica_book() -> Image.Image:
    # 32x16 squat block of bronze mica lying on its side, with three thick silvery
    # leaves peeling upward from the right end like pages.
    legend = {
        # Bronze mica ramp (cedar + cha + floorwood accents)
        "b": get_color("cha", 0),        # darkest bronze outline (#24142a)
        "1": get_color("cha", 1),        # deep bronze shadow (#3d1f30)
        "2": get_color("cedar", 1),      # dark bronze layer (#5a3b38)
        "3": get_color("cedar", 2),      # mid-dark bronze (#7a543e)
        "4": get_color("cedar", 3),      # mid bronze (#9a7048)
        "5": get_color("cedar", 4),      # warm lit bronze (#b88e5c)
        "6": get_color("cedar", 5),      # bright bronze top (#d2ac78)
        "7": get_color("cedar", 6),      # bronze rim highlight (#e6c898)
        # Silvery leaves ramp (steel + coolwhite)
        "m": get_color("steel", 0),      # darkest silver outline (#1c1c2c)
        "A": get_color("steel", 1),      # deep silver crevice (#30303f)
        "B": get_color("steel", 2),      # shaded silver thickness (#484a58)
        "C": get_color("steel", 3),      # mid-dark silver (#646874)
        "D": get_color("steel", 4),      # mid silver (#848a92)
        "E": get_color("steel", 5),      # bright silver leaf surface (#a8aeb0)
        "F": get_color("steel", 6),      # pale silver leaf surface (#cdd2d0)
        "G": get_color("coolwhite", 5),  # crisp specular edge on curling leaf (#eef2f2)
        # Contact shadow
        "s": get_color("ink", 0),        # core contact shadow (#1a1226)
        "z": get_color("pavement", 0),   # soft outer shadow (#2a2640)
    }
    grid = [
        "....................mmmm........",
        "..................mmGFFEm...mmm.",
        ".................mGFEEEDBm.mGFEm",
        "...bbbbbbbbbbbbbbmFEEDCBAm.mFEDm",
        "..b7766666666555mmEDCBAm.mmmEDCm",
        ".b76666665555544mFEDCBmmmGFEDCBm",
        ".b66555555554443mEDCBmGFEEEDCBm.",
        ".b77777666665554mDCBmFEEDDCBBm..",
        ".b44455444333221mCBmFEDCCBBAm...",
        ".b22222333222111mBmEDCBBAmmm....",
        ".b55444443333221mmDCBBAAm432b...",
        ".b22221112221111bCCBAAmm3221b...",
        ".b44433333222211bBBAmm22111bb...",
        "..bbbbbbbbbbbbbbbbmmbbbbbbbbzz..",
        "..zzsssssssssssssssssssssssszz..",
        "....zzzzzzzzzzzzzzzzzzzzzzzz....",
    ]
    return render_grid(grid, legend)


def draw_pillow_lava() -> Image.Image:
    # 32x32 three fused charcoal-colored lava pillows bulging from a common base,
    # blunt snout projecting forward (bottom-center), deep rust seams between lobes.
    legend = {
        # Charcoal basalt ramp (kuro + asphalt)
        "k": get_color("kuro", 0),       # darkest charcoal outline (#14121f)
        "1": get_color("kuro", 1),       # deep basalt shadow (#201e30)
        "2": get_color("kuro", 2),       # dark charcoal (#2f2e42)
        "3": get_color("kuro", 3),       # mid-dark charcoal (#414257)
        "4": get_color("kuro", 4),       # mid charcoal top/lit (#575a6c)
        "5": get_color("kuro", 5),       # lit charcoal crown (#727685)
        "6": get_color("kuro", 6),       # glassy basalt highlight (#949aa2)
        # Rust seam ramp (brick + orange + cha)
        "r": get_color("brick", 0),      # darkest rust crevice outline (#2e1830)
        "R": get_color("brick", 1),      # deep oxidized rust (#4a2236)
        "u": get_color("brick", 2),      # dark rust seam (#6b2c2b)
        "U": get_color("brick", 3),      # rich iron rust (#893437)
        "o": get_color("orange", 2),     # bright rust accent (#a85420)
        "O": get_color("orange", 3),     # warm oxidized ochre (#d07a2c)
        # Contact shadow
        "s": get_color("ink", 0),        # core contact shadow (#1a1226)
        "z": get_color("pavement", 0),   # outer contact shadow (#2a2640)
    }
    grid = [
        "................................",
        ".........kkkkkkkkkk.............",
        ".......kk5555444433kk...........",
        "......k56665554443332k..........",
        ".....k5665554444333221kk........",
        "....k4555544443332221112kkkk....",
        "...kk44444333322211rr1124443kk..",
        "..k55k3333222111rrrRUrr3554432k.",
        ".k5665kr22111rrrRUoOouRr4554332k",
        ".k66554krrrrrRUuooOouRr45654432k",
        "k5655443rRUUuooOOoouRr345544332k",
        "k55444332rRuuoOoouRRr3344443321k",
        "k444333221rrRUuuRRrr23344333221k",
        "k44333222111rrrrrr3322333322211k",
        "k3332222111rRUoOUr4432222221111k",
        "k332221111rRUoOOoUr544321111112k",
        "k22221111rRUoOkrkoUr55432111121k",
        "k2211111rRUoOk565koUr4433211211k",
        "k2111112rRUok56654koUr43322111kz",
        "k1111122rRUk5655443kUr3322211kzz",
        ".k111221krRk55444332kr322211kssz",
        ".kk1111k1rrk444333221k22211kssz.",
        "..kkkkk111rk443333221k1111kssz..",
        "...zsssk111k333222211k111kssz...",
        "....zsskkkkk332222111kkkkssz....",
        ".....zsssssk222211111kssssz.....",
        "......zssssk221111111ksssz......",
        ".......zssssk1111111ksssz.......",
        "........zsssskkkkkkksssz........",
        ".........zzsssssssssszz.........",
        "...........zzzzzzzzzz...........",
        "................................",
    ]
    return render_grid(grid, legend)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-wedge-prism", (16, 16), draw_wedge_prism()),
        ("fa-dwarven-mica-book", (32, 16), draw_mica_book()),
        ("fa-dwarven-pillow-lava", (32, 32), draw_pillow_lava()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()