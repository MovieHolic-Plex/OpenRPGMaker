#!/usr/bin/env python3
"""OGv2 P2-06: Korean street tree grates, storm drains, manholes, and weathered pavement decals."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


def render_grid(
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> Image.Image:
    assert len(rows) == 16, f"Expected 16 rows, got {len(rows)}"
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        assert len(row) == 16, f"Row {y} length {len(row)} != 16: {row!r}"
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                assert ch in cmap, f"Unknown symbol {ch!r} at ({x}, {y})"
                px[x, y] = cmap[ch]
    return im


def build_tree_grate(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """1. mc-prop-kr-tree-grate.png (16x16, FULL OPAQUE 256/256):
    Outer 2px granite sidewalk border, recessed dark cast-iron square grate
    with 16 radial drainage slots, and central dark-brown soil collar.
    """
    cmap = {
        # Outer 2px stone sidewalk border (top-left lit granite curb + mortar joints)
        "H": R["concrete"][6],  # #e6e2d0 sunlit corner highlight
        "L": R["concrete"][5],  # #cdc8ba lit stone bevel
        "C": R["concrete"][4],  # #b0aaa6 main stone face
        "M": R["concrete"][3],  # #908a94 shaded stone bevel
        "J": R["pavement"][2],  # #5a546c mortar joint / bottom curb lip
        "D": R["concrete"][2],  # #706a80 lower curb shadow face
        # Recessed cast-iron grate + radial slots
        "0": R["kuro"][0],      # #14121f deep recessed radial drainage slot
        "1": R["kuro"][1],      # #201e30 recessed shadow under stone lip / split seam
        "2": R["kuro"][2],      # #2f2e42 dark cast-iron bar shadow
        "3": R["kuro"][3],      # #414257 mid cast-iron rib
        "4": R["steel"][2],     # #484a58 cast-iron rib mid-light
        "5": R["steel"][3],     # #646874 lit cast-iron rib / inner collar
        "B": R["steel"][4],     # #848a92 bolt head / specular collar edge
        # Central dark-brown soil collar around trunk base (x=6..9, y=6..9)
        "s": R["soil"][0],      # #2a1a24 deep recessed soil shadow
        "d": R["soil"][1],      # #44282a dark damp soil
        "e": R["soil"][2],      # #604034 rich earth
        "f": R["soil"][3],      # #7e5c44 warm root-collar earth highlight
        "g": R["earth"][2],     # #8d6b4f tiny soil pebble highlight
    }
    rows = [
        "HLLLLLLJLLLLLLLM",  # y=0  outer granite border top
        "LCCCCCCJCCCCCCCM",  # y=1  stone border inner top
        "LC111111111112CM",  # y=2  recessed top cast-iron frame
        "LC140305203042LM",  # y=3  radial iron ribs & outer wedge slots
        "LC104305203402LM",  # y=4  radial slots converging inward
        "LC1334BBBB5333LM",  # y=5  inner octagonal cast-iron collar top
        "LC100Bsdde5003LM",  # y=6  soil bed top + left/right radial slots
        "JJ1B4Bsdfg445BJJ",  # y=7  split-plate bolted seam + central soil
        "LC125Bdeef4123CJ",  # y=8  lower split-plate seam + central soil
        "LC1005edfd2003LM",  # y=9  soil bed bottom + left/right radial slots
        "LC133254422333LM",  # y=10 inner octagonal cast-iron collar bottom
        "LC103404204303LM",  # y=11 lower radial slots
        "LC130404204033LM",  # y=12 lower radial ribs & wedge slots
        "LC233332333335LM",  # y=13 lower cast-iron frame catching light
        "MLLLLLLLJLJLLLLM",  # y=14 lower granite inner lip catching light
        "DDDDDDDDJDDDDDDJ",  # y=15 bottom granite curb front-lip shadow
    ]
    return render_grid(rows, cmap)


def build_drain_grate(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """2. mc-prop-kr-drain-grate.png (16x16, decal on transparent background):
    Galvanized steel Korean curb rainwater catch-basin grate (x=2..13, y=3..12)
    with metallic silver/slate bearing bars, welded cross-rods & 12 dark slots.
    """
    cmap = {
        "c": R["pavement"][2],  # #5a546c soft corner seating lug (TL/TR)
        "e": R["asphalt"][1],   # #2a2838 soft corner seating shadow (BL/BR)
        "0": R["kuro"][0],      # #14121f deep drainage slot void
        "w": R["tile"][0],      # #1e2440 wet catch-basin glint inside slot
        "1": R["steel"][1],     # #30303f bottom/right frame shadow edge
        "2": R["steel"][2],     # #484a58 shaded steel cross-rod / bevel
        "3": R["steel"][3],     # #646874 slate steel midtone
        "4": R["steel"][4],     # #848a92 galvanized steel main bar
        "5": R["steel"][5],     # #a8aeb0 bright galvanized steel bar
        "6": R["steel"][6],     # #cdd2d0 specular galvanized highlight
    }
    rows = [
        "................",  # y=0
        "................",  # y=1
        "................",  # y=2
        "..c6655544444c..",  # y=3  sunlit galvanized top angle-frame
        "..500w30030w02..",  # y=4  drainage slot row 1 + cross-rods (x=6,9)
        "..566565544432..",  # y=5  galvanized steel bar 1
        "..50w03w020002..",  # y=6  drainage slot row 2
        "..455454443332..",  # y=7  galvanized steel bar 2
        "..400020w200w1..",  # y=8  drainage slot row 3
        "..454444333321..",  # y=9  galvanized steel bar 3
        "..30w02002w001..",  # y=10 drainage slot row 4
        "..344335233321..",  # y=11 lower galvanized frame + center lock lug
        "..e2211211111e..",  # y=12 front-bottom recessed curb bevel
        "................",  # y=13
        "................",  # y=14
        "................",  # y=15
    ]
    return render_grid(rows, cmap)


def build_manhole_kr(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """3. mc-prop-kr-manhole-kr.png (16x16, decal on transparent background):
    Circular Korean cast-iron municipal manhole cover (radius ~6px centered,
    x=2..13, y=2..13) with beveled metallic rim, pry notches, concentric waffle
    stud pattern & central Korean Taegeuk municipal emblem (zero text).
    """
    cmap = {
        # Outer seating collar & beveled cast-iron rim
        "o": R["ibushi"][2],    # #464558 outer collar top-left soft contour
        "d": R["kuro"][2],      # #2f2e42 outer collar mid-dark contour
        "k": R["kuro"][1],      # #201e30 inner circular groove / recessed waffle pit
        "n": R["kuro"][0],      # #14121f keyhole pry-notch / deepest shadow
        "h": R["steel"][5],     # #a8aeb0 sunlit metallic bevel highlight
        "l": R["ibushi"][5],    # #9c9ca0 warm cast-iron bevel light
        "m": R["ibushi"][4],    # #7c7d88 raised waffle stud (lit) / mid rim
        "s": R["ibushi"][3],    # #5f5f70 raised waffle stud (shaded) / lower rim
        "p": R["ibushi"][1],    # #302e42 recessed waffle pocket
        # Central 4x4 Korean municipal Taegeuk emblem (weathered enamel/iron)
        "R": R["brick"][5],     # #c47452 sunlit upper Taegeuk swirl crest
        "r": R["brick"][4],     # #a8503e upper Taegeuk weathered crimson
        "q": R["brick"][3],     # #893437 shaded crimson swirl tail
        "B": R["tile"][4],      # #7088a0 lit lower Taegeuk slate-blue swirl
        "b": R["tile"][3],      # #546a88 mid municipal slate-blue
        "u": R["tile"][2],      # #3e5070 shaded municipal slate-blue
    }
    rows = [
        "................",  # y=0
        "................",  # y=1
        ".....oooood.....",  # y=2   width 6  (x=5..10)
        "....ohhhhlld....",  # y=3   width 8  (x=4..11)
        "...ohmkpmkpmd...",  # y=4   width 10 (x=3..12)
        "..ohmpkpmpkpmd..",  # y=5   width 12 (x=2..13)
        "..ohkpmrqsmpkd..",  # y=6   width 12 - top of 4x4 emblem (x=6..9)
        "..nkmprRbukpmd..",  # y=7   width 12 - left pry-notch + Taegeuk swirl
        "..olpmqBbumpkn..",  # y=8   width 12 - Taegeuk swirl + right pry-notch
        "..olkpsbuspkmd..",  # y=9   width 12 - bottom of 4x4 emblem (x=6..9)
        "..odspkpmpkpsd..",  # y=10  width 12 (x=2..13)
        "...odspkpspsd...",  # y=11  width 10 (x=3..12)
        "....odssmmmd....",  # y=12  width 8  (x=4..11)
        ".....oddddk.....",  # y=13  width 6  (x=5..10)
        "................",  # y=14
        "................",  # y=15
    ]
    return render_grid(rows, cmap)


def build_stain_oil(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """4. mc-prop-kr-stain-oil.png (16x16, decal on transparent background):
    Weathered asphalt/alley dark slate & brown oil/grease stain cluster
    (~52 opaque pixels, organic irregular shape + satellite drips, no box).
    """
    cmap = {
        "a": R["tarmac"][2],    # #434151 feathered outer asphalt damp edge
        "b": R["asphalt"][2],   # #3a3848 weathered dark slate stain margin
        "c": R["stone"][1],     # #4a3a52 warm brownish-slate outer seep
        "d": R["soil"][1],      # #44282a dark brown grease ring
        "e": R["cha"][1],       # #3d1f30 aged motor-oil brown-plum tone
        "f": R["asphalt"][1],   # #2a2838 deep dark-slate oil body
        "g": R["soil"][0],      # #2a1a24 concentrated grease core
        "h": R["asphalt"][0],   # #1c1a2c darkest oil puddle center
        "s": R["tile"][0],      # #1e2440 subtle petrol slick sheen pixel
        "t": R["ibushi"][2],    # #464558 subtle oily surface glint
    }
    rows = [
        "................",  # y=0
        "................",  # y=1
        "................",  # y=2
        "......cab.......",  # y=3  (3)
        "....acdfeba.....",  # y=4  (7)
        "...bdefghfeca...",  # y=5  (10)
        "...cdfsthgfeba..",  # y=6  (11)
        "....bdfghfedb...",  # y=7  (9)
        ".....acedfba....",  # y=8  (7)
        ".......bca..ba..",  # y=9  (5) main tail + right drip
        "...........cdb..",  # y=10 (3) satellite grease spot
        "....ac......a...",  # y=11 (3) tiny left-lower drip
        "....db..........",  # y=12 (2)
        "................",  # y=13
        "................",  # y=14
        "................",  # y=15
    ]
    return render_grid(rows, cmap)


def build_crack_patch(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """5. mc-prop-kr-crack-patch.png (16x16, decal on transparent background):
    Branched pavement hairline crack & dark-slate tar overband seal line
    (~43 opaque pixels).
    """
    cmap = {
        "t": R["asphalt"][0],   # #1c1a2c deep fissure / black-slate tar core
        "k": R["kuro"][1],      # #201e30 dark tar overband seal
        "s": R["asphalt"][1],   # #2a2838 tar seal body / main crack
        "m": R["asphalt"][2],   # #3a3848 tar seal feathered shoulder / hairline
        "f": R["tarmac"][2],    # #434151 fine hairline crack tip
        "l": R["asphalt"][4],   # #615f6e sunlit spalled crack lip highlight
    }
    rows = [
        "................",  # y=0
        "................",  # y=1
        "..fm............",  # y=2  (2) upper-left hairline start
        "...sm.......f...",  # y=3  (3) + upper-right branch tip
        "....skl...fm....",  # y=4  (5) tar seal begins + fork
        ".....kt..sm.....",  # y=5  (4)
        "......ktsl......",  # y=6  (4) Y-junction tar patch
        "......mkt.......",  # y=7  (3) central tar overband seal
        "......smkt......",  # y=8  (4) lower Y-junction
        ".....sm..ktl....",  # y=9  (5) lower-left fork + main tar seal
        "....sm....sk....",  # y=10 (4)
        "...fm......skm..",  # y=11 (5)
        "..f.........sm..",  # y=12 (3)
        ".............mf.",  # y=13 (2) lower-right hairline tip
        "................",  # y=14
        "................",  # y=15
    ]
    return render_grid(rows, cmap)


def build_leaf_litter(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """6. mc-prop-kr-leaf-litter.png (16x16, decal on transparent background):
    Scattered golden-yellow ginkgo fan leaves & warm autumn orange leaves
    (~58 opaque pixels) resting naturally on sidewalks/alleys.
    """
    cmap = {
        # Golden ginkgo fan leaves
        "Y": R["yellow"][5],    # #f8eca0 bright sunlit ginkgo fan tip
        "y": R["yellow"][4],    # #ecd060 golden-yellow ginkgo blade
        "g": R["yellow"][3],    # #d4ac38 rich ginkgo gold midtone
        "d": R["yellow"][2],    # #aa8024 shaded ginkgo leaf fold
        "s": R["yellow"][1],    # #7a5420 tiny ginkgo petiole / stem
        # Warm autumn orange/amber leaves
        "O": R["orange"][4],    # #e8a448 sunlit autumn orange leaf
        "o": R["orange"][3],    # #d07a2c warm autumn orange midtone
        "r": R["orange"][2],    # #a85420 deep russet-orange leaf edge
        # Crisp opaque ground contact shadow under leaf edges
        "u": R["soil"][1],      # #44282a warm dark leaf contact shadow
    }
    rows = [
        "................",  # y=0
        "................",  # y=1
        "...........Yy...",  # y=2  (2) stray top-right ginkgo fan
        "..yg.......gds..",  # y=3  (5) stray top-left & top-right fans
        "..dsu...........",  # y=4  (3)
        "......Yyg.......",  # y=5  (3) main drift upper ginkgo fan
        ".....yygOor.....",  # y=6  (6) overlapping golden & orange leaves
        "....Yygdoru.....",  # y=7  (7) lush autumn drift core
        "....gdsuYyyg....",  # y=8  (8) bright second ginkgo fan overlapping
        ".....Oo.ygdu....",  # y=9  (6) warm orange leaf + ginkgo shadow
        ".....oru..Yy....",  # y=10 (5) lower drift + stray right ginkgo
        "..Yy......ygdu..",  # y=11 (6) stray bottom-left & bottom-right fans
        "..gdu......su...",  # y=12 (5)
        "...s............",  # y=13 (1) tiny stem tip
        "................",  # y=14
        "................",  # y=15
    ]
    return render_grid(rows, cmap)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)
    ramps = load_ramps()

    specs: list[tuple[str, Image.Image, tuple[int, int]]] = [
        ("mc-prop-kr-tree-grate.png", build_tree_grate(ramps), (256, 256)),
        ("mc-prop-kr-drain-grate.png", build_drain_grate(ramps), (110, 125)),
        ("mc-prop-kr-manhole-kr.png", build_manhole_kr(ramps), (100, 130)),
        ("mc-prop-kr-stain-oil.png", build_stain_oil(ramps), (35, 65)),
        ("mc-prop-kr-crack-patch.png", build_crack_patch(ramps), (30, 55)),
        ("mc-prop-kr-leaf-litter.png", build_leaf_litter(ramps), (40, 75)),
    ]

    all_ok = True
    for filename, img, (min_op, max_op) in specs:
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        in_range = min_op <= rep.opaque_pixels <= max_op
        status = "PASS" if (rep.ok and in_range) else "FAIL"
        if status != "PASS":
            all_ok = False
        print(
            f"{status} | {filename:28s} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels:3d} (target {min_op}..{max_op}) | "
            f"colors={rep.unique_colors:2d} | pv={rep.palette_violations} | "
            f"av={rep.alpha_violations} | pure_black={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}"
        )
        if rep.errors:
            print(f"  errors: {rep.errors}")

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
