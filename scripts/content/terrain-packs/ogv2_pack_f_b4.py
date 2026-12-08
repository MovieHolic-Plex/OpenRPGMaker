#!/usr/bin/env python3
"""1-Pass object-gen-v2 Carbon Medium remake for Pack F Batch 4 (Badlands Desert & Scrap Props).

Targets (100% locked to harness/object-gen-v2/palettes/fable-city.json, pv=0, av=0, black=0):
  1. scrap-signpost (16x48, 1x3)
  2. saguaro-cactus (16x32, 1x2)
  3. desert-rocks   (32x16, 2x1)
  4. oil-drums      (32x16, 2x1)
Also renders a 4x nearest-neighbor QA contact sheet to:
  tiledata/modern-city/global2000/terrain_packs/pack_f_props/_qa_b4_4x.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Mapping

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
PACK_F_DIR = (
    REPO_ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_f_props"
)
QA_SHEET_PATH = PACK_F_DIR / "_qa_b4_4x.png"


def _hex_rgba(hex_str: str) -> tuple[int, int, int, int]:
    s = hex_str.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {name: [_hex_rgba(c) for c in cols] for name, cols in raw.items()}


def render_grid(
    rows: list[str],
    cmap: Mapping[str, tuple[int, int, int, int] | None],
    expected_size: tuple[int, int],
) -> Image.Image:
    ew, eh = expected_size
    if len(rows) != eh:
        raise ValueError(f"Expected {eh} rows, got {len(rows)}")
    im = Image.new("RGBA", (ew, eh), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        if len(row) != ew:
            raise ValueError(f"Row {y} width={len(row)}, expected {ew}: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in cmap:
                raise KeyError(f"Unmapped token {ch!r} at ({x}, {y})")
            col = cmap[ch]
            if col is not None:
                px[x, y] = col
    return im


def build_scrap_signpost(R: Mapping[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """16x48 (1x3): Crooked wasteland timber/pipe signpost in desert rocks."""
    cmap: dict[str, tuple[int, int, int, int] | None] = {
        # Cast shadow
        "s": R["ink"][0],       # #1a1226 deep grounded shadow
        "S": R["kuro"][1],      # #201e30 outer shadow rim
        # Weathered timber post
        "w": R["wood"][0],      # #1e1420 dark wood contour
        "W": R["wood"][2],      # #4a2e2c shaded wood
        "m": R["wood"][4],      # #7e5536 mid timber
        "M": R["cedar"][4],     # #b88e5c sunlit timber grain
        "T": R["cedar"][6],     # #e6c898 3/4 top wood end-grain highlight
        "t": R["cedar"][5],     # #d2ac78 3/4 top wood mid
        # Iron pipe, clamps, cross-brace & bolts
        "k": R["steel"][0],     # #1c1c2c dark steel outline
        "p": R["steel"][1],     # #30303f dark pipe shade
        "P": R["steel"][3],     # #646874 mid steel pipe
        "I": R["steel"][5],     # #a8aeb0 sunlit pipe highlight
        "B": R["steel"][6],     # #cdd2d0 bright bolt/rivet head
        # Upper left-pointing crooked rusted sheet-metal arrow
        "r": R["brick"][0],     # #2e1830 dark rust contour
        "d": R["brick"][2],     # #6b2c2b deep rust shadow
        "R": R["brick"][4],     # #a8503e rusted red-ochre face
        "O": R["rooftile"][4],  # #c67832 sunlit warm rust sheet
        "H": R["rooftile"][5],  # #e0a04c 3/4 top sheet-metal bevel highlight
        "G": R["rooftile"][6],  # #ecdb95 specular top-left glint
        # Middle right-pointing weathered steel-blue arrow
        "b": R["tile"][0],      # #1e2440 dark steel-blue contour
        "u": R["tile"][1],      # #2c3858 shaded steel-blue
        "U": R["tile"][3],      # #546a88 mid steel-blue
        "A": R["tile"][4],      # #7088a0 sunlit steel-blue face
        "E": R["tile"][6],      # #b8c8d0 3/4 top bevel of blue sign
        # Highway route shield plate & faded lettering
        "n": R["navy"][1],      # #181c4c shield navy header shade
        "N": R["navy"][3],      # #3a468c shield navy header sunlit
        "c": R["cream"][2],     # #ab9a78 weathered enamel shade
        "C": R["cream"][4],     # #e4d6a8 sun-bleached shield cream
        "L": R["cream"][5],     # #f2e8c4 faded lettering stroke / bright rim
        "Y": R["yellow"][4],    # #ecd060 faded amber arrow chevron accent
        # Desert sandstone rock cairn base & dry twig
        "x": R["cha"][1],       # #3d1f30 rock crevice outline
        "q": R["cha"][3],       # #77423a shaded sandstone/rust streak
        "Q": R["cha"][5],       # #b47a4c mid ochre rock
        "F": R["cha"][6],       # #d0a068 sunlit sandstone facet
        "g": R["straw"][3],     # #aa9c5c dry desert grass stem
        "y": R["straw"][5],     # #e4dca4 dry grass sunlit tip
    }
    rows = [
        "................",  # 00
        "......wTTw......",  # 01 3/4 timber post top bevel
        ".....wTttmw.....",  # 02
        ".....wMmWmw.....",  # 03 weathered vertical wood grain
        ".....kBIppk.....",  # 04 upper iron pipe collar + bolt
        ".....wMmWWrrr...",  # 05 crooked left-arrow upper tail starts high on right
        "...rGHHHHHOORr..",  # 06 3/4 sunlit sheet-metal top bevel stepping down-left
        "..rHOOROOLLRRdr.",  # 07 arrow upper barb + faded cream lettering
        ".rHORLYBLRLRdRr.",  # 08 централ bolt B + faded strokes
        "rGOORRLdRddRdr..",  # 09 x=0 sharp left arrow tip!
        ".rrOOOOddddrr...",  # 10 lower arrow barb + rusted underside
        "..rrrrwMmWwr....",  # 11 lower barb tip + post emerging
        "......wMWWwk....",  # 12 shadow cast onto timber post
        "..bEEEAUMmWw....",  # 13 crooked right-arrow notched tail starts high-left
        ".bEEAAAAUUUbb...",  # 14 3/4 sunlit blue-metal top bevel stepping down-right
        "..buAULqBLAAEbb.",  # 15 notched V-tail at x=2 + bolt B + rust patch q
        ".bUAULLqqLUAAAEb",  # 16 faded lettering + right chevron upper wing
        ".buuUUqdUUAAAAEb",  # 17 x=15 right arrow tip!
        "..bbbbuuUUUUuub.",  # 18 lower edge stepping down-right
        ".....wMmWbbuub..",  # 19 timber post + right arrow lower barb
        "...kBIPPPPIBk...",  # 20 bolted angle-iron cross-brace with twin end bolts
        "...kppwMWWppk...",  # 21 cross-brace shadow & clamp
        ".....kBIIPk.....",  # 22 timber-to-pipe upper splice collar
        "...bLLwWWwbLb...",  # 23 twin scalloped crown peaks of highway route shield
        "..bLNNnNNnNRdr..",  # 24 weathered navy route header + rusted right corner
        "...bNNCLLCNdr...",  # 25 pinched highway shield waist!
        "..bLCCCLCCCqRr..",  # 26 flared shield shoulders (sun-bleached cream + rust)
        "..bLCwwCwwCCdr..",  # 27 dark faded route numerals ("66" top)
        "..bLCwCCwCCCqr..",  # 28 route numerals mid
        "..bLCwwCwwCqdr..",  # 29 route numerals bottom loop
        "...bLCCCCcCdr...",  # 30 tapering rounded shield belly
        "...rbcCCCcdr....",  # 31 narrowing lower curve
        "....rrbccdr.....",  # 32 pointed highway shield bottom tip
        ".....kppppk.....",  # 33 shield shadow on iron pipe shaft
        ".....kIPqpk.....",  # 34 cylindrical rusted galvanized pipe
        ".....kIPppk.....",  # 35
        "....kBIPPIBk....",  # 36 heavy bolted pipe flange coupler
        "....kppPqpkk....",  # 37
        ".....kIPqpk.....",  # 38
        ".....kIPppk.y...",  # 39 dry desert grass tip on right
        "...xxFFkppkgy...",  # 40 sculpted desert rock cairn wedging pipe base
        "..xFFQQRQqxgg...",  # 41 sunlit left rock + terracotta center stone
        ".xFQQddRRQFFxx..",  # 42 stepped rock strata & right boulder facet
        ".xQddxxdQQFQqxs.",  # 43 deep rust crevices + cast shadow begins
        ".xxqqQFFQqqxxssS",  # 44 front pebble + grounded opaque shadow
        "..xxxQqqdxxxsssS",  # 45 rock base contour + wide right shadow
        "....sssssSSSSSS.",  # 46 grounded shadow footprint
        "......sSSSSS....",  # 47 soft stepped opaque shadow tail
    ]
    return render_grid(rows, cmap, (16, 48))


def build_saguaro_cactus(R: Mapping[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """16x32 (1x2): Fluted desert saguaro with asymmetric curved twin arms & crown bloom."""
    cmap: dict[str, tuple[int, int, int, int] | None] = {
        # Grounded cast shadow
        "s": R["ink"][0],       # #1a1226 deep shadow core
        "S": R["kuro"][1],      # #201e30 shadow outer step
        # Golden desert saguaro bloom
        "W": R["yellow"][5],    # #f8eca0 sunlit golden-white petal tip
        "Y": R["yellow"][4],    # #ecd060 golden petal
        "O": R["orange"][4],    # #e8a448 warm amber flower center
        "o": R["yellow"][2],    # #aa8024 flower calyx base
        # Cactus body & fluted vertical ribs (top-left sunlit -> deep olive right)
        "k": R["foliage"][0],   # #0e2024 deep shaded right contour / arm crease
        "d": R["moss"][0],      # #232a1c dark olive-green contour
        "e": R["foliage"][1],   # #163428 upper left warm dark contour
        "m": R["moss"][1],      # #3a4526 deep olive rib valley / right shade
        "g": R["foliage"][2],   # #204c2c shaded green groove
        "G": R["moss"][2],      # #566432 mid-dark olive fluted groove
        "f": R["foliage"][3],   # #2f6a36 rich cactus green midtone
        "M": R["moss"][3],      # #768644 olive-sage rib midtone
        "F": R["foliage"][4],   # #4b8c3c sunlit green rib
        "L": R["foliage"][5],   # #73b83e bright sunlit left rib ridge
        "H": R["moss"][4],      # #98a85e warm sunlit sage highlight
        "B": R["moss"][5],      # #bcc884 top dome & spine-areole glint
        # Woody corking, desert pebbles & sandy soil mound
        "n": R["straw"][4],     # #cabe7c tiny spine node / dry pebble glint
        "c": R["straw"][2],     # #857644 lower trunk corking
        "p": R["soil"][1],      # #44282a dark pebble crevice
        "P": R["soil"][3],      # #7e5c44 desert soil mid
        "q": R["cha"][4],       # #95593f warm ochre stone
        "Q": R["cha"][6],       # #d0a068 sunlit desert pebble
    }
    rows = [
        "................",  # 00
        "......WYW.......",  # 01 golden desert saguaro crown blossom
        ".....WYOYo......",  # 02 sunlit petals + warm amber center
        ".....eBBLgd.....",  # 03 rounded 3/4 dome crown of main trunk
        "....eBLHLFmk....",  # 04 sunlit top-left dome + fluted ribs start
        "....eLGFMFmk.WY.",  # 05 trunk ribs + tiny golden bud on high right arm!
        "....eBnFMgmk.eBd",  # 06 spine node n + right arm rounded 3/4 dome tip
        "....eLGFMFmkdHLk",  # 07 x=11 1px sky gap! right arm x=12..15
        "....eLGFMgmkeFMk",  # 08 vertical fluted ribs on trunk & right arm
        "....eHGMFMmkeFmk",  # 09
        ".eBd.eLGFgmkdHmk",  # 10 left arm rounded 3/4 dome tip (asymmetric lower!)
        "eBLk.eLGFMmkeFMk",  # 11 x=4 1px sky gap! left arm x=0..3
        "eHLk.eBnFMmkeFmk",  # 12 sunlit left rib on left arm
        "eLFk.eLGFgmkdGmk",  # 13
        "eLFk.eLGFMmkeFMk",  # 14 right arm prepares to curve into elbow
        "eHmk.eLGFMFmHFMk",  # 15 right arm curved U-elbow joins trunk at y=15..17!
        "eLFk.eBnFMgMMMmk",  # 16 smooth shaded underside of right elbow
        "eLFk.eLGFMFmmkk.",  # 17 right elbow lower contour rounds into trunk
        "eHmk.eLGFMgmk...",  # 18 left arm prepares to curve into lower U-elbow
        "eLFFeLGFMFMmk...",  # 19 left arm U-elbow bridges x=4 smoothly!
        ".eLLLLGFMFgmk...",  # 20 continuous sunlit curve around left elbow
        "..edggLGFMMmk...",  # 21 shaded underside of left U-elbow
        "....dLGFMgmk....",  # 22 main fluted cylindrical trunk below arms
        "....dLGFMMmk....",  # 23
        "....dHnFMgmk....",  # 24 subtle spine node highlight
        "....dLGFMMmk....",  # 25
        "....dFcGMcmk....",  # 26 natural woody desert corking near root collar
        "...pQdcMcmmQp...",  # 27 arid desert pebbles & soil around trunk base
        "..pQQpccmmqQqpS.",  # 28 sunlit pebbles + grounded shadow starts right
        "..ppqQPppPqpppsS",  # 29 pebble crevices + cast shadow stretching right
        "....pssssssSSSSS",  # 30 opaque cast shadow echoing trunk + right arm
        ".......ssssSSS..",  # 31 grounded shadow tail
    ]
    return render_grid(rows, cmap, (16, 32))


def build_desert_rocks(R: Mapping[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """32x16 (2x1): Stratified badlands red-ochre sandstone boulder cluster + dry scrub."""
    cmap: dict[str, tuple[int, int, int, int] | None] = {
        # Grounded opaque cast shadow
        "s": R["ink"][0],       # #1a1226 deep grounded shadow
        "S": R["kuro"][1],      # #201e30 outer shadow step
        # Stratified red-ochre & terracotta sandstone ramps
        "k": R["brick"][0],     # #2e1830 deep canyon fracture / dark rust contour
        "d": R["brick"][1],     # #4a2236 dark horizontal bedding crevice
        "r": R["brick"][2],     # #6b2c2b shaded rust cliff face
        "R": R["brick"][3],     # #893437 rich red sandstone stratum
        "B": R["brick"][4],     # #a8503e sunlit terracotta rock face
        "C": R["brick"][5],     # #c47452 bright terracotta ledge
        "P": R["brick"][6],     # #dc9c74 warm sandstone rim highlight
        # Ochre / mesa caprock tones
        "x": R["cha"][1],       # #3d1f30 dark ochre base contour
        "q": R["cha"][3],       # #77423a eroded ochre-brown mid-dark
        "Q": R["cha"][4],       # #95593f warm sandstone midtone
        "O": R["cha"][5],       # #b47a4c ochre stratum highlight
        "F": R["cha"][6],       # #d0a068 3/4 sunlit sandstone top plane
        "T": R["rooftile"][4],  # #c67832 vibrant badlands orange-ochre band
        "H": R["rooftile"][5],  # #e0a04c crisp top-left sunlit facet
        "G": R["rooftile"][6],  # #ecdb95 sharpest NW caprock edge glint
        # Dry desert scrub tuft & arid talus soil
        "w": R["soil"][1],      # #44282a woody scrub root / dark talus
        "m": R["moss"][1],      # #3a4526 shaded desert sage leaf
        "M": R["moss"][3],      # #768644 dry olive desert brush
        "g": R["straw"][3],     # #aa9c5c dry desert twig mid
        "y": R["straw"][5],     # #e4dca4 sunlit dry scrub tip
    }
    rows = [
        "................................",  # 00
        "......xGGHHHFFx.................",  # 01 main mesa boulder 3/4 sunlit caprock
        ".....xGHHFFFFOFxx...............",  # 02 broad flat-ish 3/4 top sandstone plane
        "....xGHFFOQQFFFOFx..xGHHFFx.....",  # 03 right stepped outcrop caprock starts
        "...xGFFOOBBBCCOOQrxxGHFFFOFx....",  # 04 twin 3/4 sunlit rock plateaus + canyon
        "..xGFOOBBTTTTBRRdrkGHFFOOBCFx...",  # 05 upper terracotta stratum + deep fracture k
        "..xFFddddRRRRrddrkdFFOOBBTTBrx..",  # 06 crisp horizontal bedding crevice d!
        ".xGHFCCOOBBBBQdrkddBBddRRRRRrx..",  # 07 stepped-out sunlit mid sandstone ledge
        ".xFFOOTTTBRRRQrkdFCOOBBBTTBRrk.y",  # 08 stratified red-ochre bands + scrub tip
        ".xBBdddddrrrrdkxFOOddddRRRRdrwyM",  # 09 second eroded horizontal seam + dry scrub
        "xGFOOCCCBBQQQrkkBBOOCCBBQQQrwMgm",  # 10 lower stepped ledge + foreground talus
        "xFOOBBRRRRrrdkrQRRddxFFOQQrdwmMm",  # 11 foreground talus stone x=19..25 + brush
        "xQqdddrQQQrrkkrqrrdxFOOBQrkwmgms",  # 12 sculpted irregular rocky toes + shadow
        ".xxqqQQrrddkssxxdddxQrrddxwmmssS",  # 13 grounded shadow hugging rock crevices
        "..xxxxkkkssssSSxxxxkkkksssssSSSS",  # 14 continuous grounded opaque cast shadow
        ".....ssssSSSSSS....sssssSSSSS...",  # 15 soft stepped shadow footprint
    ]
    return render_grid(rows, cmap, (32, 16))


def build_oil_drums(R: Mapping[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """32x16 (2x1): Offset pair of 3/4 cylindrical 55-gal barrels + glossy dark oil spill."""
    cmap: dict[str, tuple[int, int, int, int] | None] = {
        # Grounded cast shadow & dark viscous oil spill puddle
        "s": R["kuro"][1],      # #201e30 grounded cast shadow
        "S": R["asphalt"][1],   # #2a2838 outer shadow feather (opaque)
        "o": R["kuro"][0],      # #14121f deep pitch oil spill core (non-black!)
        "O": R["navy"][0],      # #0e1030 rich dark petroleum sheen core
        "e": R["ink"][1],       # #2b203f viscous oil puddle rim
        "g": R["glass"][2],     # #224868 slick oil specular reflection
        # Metallic bung caps & stencil accents
        "W": R["steel"][6],     # #cdd2d0 bright bung cap highlight
        "M": R["steel"][4],     # #848a92 metallic bung mid / oil glint
        "p": R["steel"][1],     # #30303f bung socket shadow
        "Y": R["yellow"][4],    # #ecd060 brass bung / hazard stripe glint
        "L": R["coolwhite"][4], # #dde2e8 faded stencil mark on blue drum
        # Left Barrel: Rusted Crimson-Red (x=2..12, y=0..13)
        "k": R["maple"][0],     # #2c1024 dark crimson-brown contour
        "d": R["maple"][1],     # #4c1428 deep shaded crimson right side / rib groove
        "r": R["red"][1],       # #641a30 dark crimson cylinder shade
        "R": R["red"][2],       # #8e2a30 rich crimson body midtone
        "C": R["red"][3],       # #b84434 bright crimson mid-left & recessed lid
        "H": R["red"][4],       # #d86a44 sunlit cylinder vertical highlight
        "P": R["red"][5],       # #ee9a6a specular rim & rolling rib highlight
        # Rust weathering shared across barrels
        "q": R["cha"][3],       # #77423a dark rust patch
        "Q": R["cha"][4],       # #95593f warm rust streak
        # Right Barrel: Weathered Industrial Steel-Blue (x=13..23, y=1..14, +1px forward)
        "n": R["tile"][0],      # #1e2440 dark steel-blue contour
        "u": R["tile"][1],      # #2c3858 deep shaded steel-blue right side
        "U": R["tile"][2],      # #3e5070 shaded steel-blue / sunken lid
        "B": R["tile"][3],      # #546a88 mid steel-blue body
        "A": R["tile"][4],      # #7088a0 sunlit steel-blue cylinder
        "T": R["tile"][5],      # #92a8b8 bright steel-blue highlight
        "E": R["tile"][6],      # #b8c8d0 specular chime lip & rolling rib glint
    }
    rows = [
        ".....kPPPrr.....................",  # 00 crimson barrel raised back chime arc
        "...kPPCCCCRr...nEEETTu..........",  # 01 crimson 3/4 lid + steel-blue back chime
        "..kPCWpCCQpRk.nETUUBBUun........",  # 02 crimson bung W & vent p + blue 3/4 lid
        "...kCRRCCRRrknETWpUUQpBUn.......",  # 03 crimson lid front shadow + blue bungs!
        "..kCHPPPPPRdk.nTUUqBBUun........",  # 04 crimson curved front chime + blue lid
        "..kCHHRRQRrdknETEEEEEBUn........",  # 05 crimson upper wall + blue front chime lip
        "..kPPCRRRdrdk.nBTAAABUun........",  # 06 crimson rib 1 sides + blue upper wall
        "..kdHPPHRRddk.nEEABBUUun........",  # 07 crimson rib 1 center dip + blue rib 1 sides
        "..kCHHRqRRrdk.nuTEELqUun........",  # 08 rust patch q + blue rib 1 center & stencil L
        "..kPPCQRRdrdk.nBTAALYUun........",  # 09 crimson rib 2 sides + faded hazard mark LY
        "..kdHPPHRRddk.nEEAABqUun..ees...",  # 10 crimson rib 2 center + blue rib 2 + oil edge
        "..kCHHRRRRrdk.nuTEEBUoun.egoOes.",  # 11 blue rib 2 center + seam oil drip o + puddle!
        "...kCHHRRQrdk.nBTAAqBoOoeMgoOOes",  # 12 crimson bottom curve + oil seep into puddle
        "....kkRRRRkkee.nBTAABoOOooOOOOes",  # 13 crimson base + dark glossy oil spill pool
        ".....ssssseooOe.nnBBBuoOOOOOOees",  # 14 between-drum oil pool + blue curved base
        "..........eeooes..ssssseeeeeessS",  # 15 grounded shadow + viscous oil spill rim
    ]
    return render_grid(rows, cmap, (32, 16))


def build_qa_sheet(
    items: list[tuple[str, Path, SpriteReport]],
    out_path: Path,
    scale: int = 4,
) -> None:
    """Save a crisp 4x nearest-neighbor QA contact sheet with checkerboard & metrics."""
    cell_w, cell_h = 220, 260
    canvas = Image.new("RGBA", (cell_w * len(items), cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(canvas)

    for idx, (slug, sp_path, rep) in enumerate(items):
        x0 = idx * cell_w
        draw.rectangle(
            [x0 + 6, 8, x0 + cell_w - 6, cell_h - 8],
            fill=(34, 39, 52, 255),
            outline=(68, 78, 98, 255),
        )
        # Checkerboard stage
        st_x0, st_y0, st_x1, st_y1 = x0 + 14, 46, x0 + cell_w - 14, cell_h - 18
        chk = 8
        for cy in range(st_y0, st_y1, chk):
            for cx in range(st_x0, st_x1, chk):
                tone = (48, 54, 68, 255) if ((cx // chk) + (cy // chk)) % 2 == 0 else (40, 45, 58, 255)
                draw.rectangle([cx, cy, min(cx + chk - 1, st_x1), min(cy + chk - 1, st_y1)], fill=tone)
        draw.rectangle([st_x0, st_y0, st_x1, st_y1], outline=(82, 94, 118, 255))

        im = Image.open(sp_path).convert("RGBA")
        scaled = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        px = st_x0 + ((st_x1 - st_x0) - scaled.width) // 2
        py = st_y0 + ((st_y1 - st_y0) - scaled.height) // 2
        canvas.alpha_composite(scaled, (px, py))

        draw.text((x0 + 12, 13), f"{idx + 1}. {slug}", fill=(238, 242, 250, 255))
        meta = f"{rep.width}x{rep.height} | {rep.unique_colors}c | pv={rep.palette_violations} av={rep.alpha_violations}"
        draw.text((x0 + 12, 28), meta, fill=(158, 218, 172, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def main() -> int:
    ramps = load_ramps()
    allowed = load_palette(PALETTE_PATH)

    builders = [
        ("scrap-signpost", build_scrap_signpost),
        ("saguaro-cactus", build_saguaro_cactus),
        ("desert-rocks", build_desert_rocks),
        ("oil-drums", build_oil_drums),
    ]

    qa_entries: list[tuple[str, Path, SpriteReport]] = []
    all_ok = True

    for slug, fn in builders:
        im = fn(ramps)
        out_png = PACK_F_DIR / slug / f"{slug}.png"
        out_png.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_png)

        rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"[{status}] {slug}: {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels} | colors={rep.unique_colors} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels}"
        )
        if not rep.ok:
            all_ok = False
        qa_entries.append((slug, out_png, rep))

    build_qa_sheet(qa_entries, QA_SHEET_PATH, scale=4)
    print(f"QA 4x sheet -> {QA_SHEET_PATH}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
