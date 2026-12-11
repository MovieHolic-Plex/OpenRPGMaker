#!/usr/bin/env python3
"""Wild-Frontier Terrain Expansion (Wave T3) — 16 Transparent 2-Layer Ground Blending Decals.

Crafts 16 hand-authored transparent RGBA ground decals strictly locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, strict binary alpha 0|255, passable upper/layer-2 under feet):
  1. `decal-grass-rock-chips.png` (32x16)     — 풀밭 바위조각
  2. `decal-rain-puddle.png` (32x16)          — 빗물 웅덩이
  3. `decal-mud-footprints.png` (32x16)       — 진흙 발자국
  4. `decal-sand-wind-ripples.png` (32x16)    — 모래 바람결
  5. `decal-snow-drift-edge.png` (32x16)      — 눈더미 가장자리
  6. `decal-lava-crack-glow.png` (32x16)      — 용암 균열불꽃
  7. `decal-water-weeds.png` (32x16)          — 수초·부평초
  8. `decal-stone-moss-crevice.png` (32x16)   — 이끼 틈새
  9. `decal-broken-roof-tiles.png` (32x16)    — 부서진 기와
 10. `decal-shells-starfish.png` (32x16)      — 조개껍질·불가사리
 11. `decal-acorns-pinecones.png` (16x16)     — 도토리·솔방울
 12. `decal-yellow-dandelions.png` (32x16)    — 노란 민들레
 13. `decal-red-poppies.png` (32x16)          — 붉은 양귀비
 14. `decal-ancient-rune-carving.png` (32x16) — 고대 룬각인
 15. `decal-stepping-stones.png` (32x16)      — 징검다리 돌
 16. `decal-hill-slope-shadow.png` (32x16)    — 언덕 사면 그림자

Outputs a 4x visual QA contact sheet rendering all 16 decals over matching ground backgrounds!
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
sys.path.insert(0, str(WORKSPACE / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = WORKSPACE / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
DECALS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "decals"
QA_OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "7b69465e48d4761c0bbd4dbbfd826f767c34d7e9bb339dcb181b7e18d3191651/"
    "antigravity-acp/brain/2bed9b9f-101f-4ec2-b9e7-b1d1e23752d4/scratch/wf_terrain_qa"
)

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {
        k: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for k, hexes in raw.items()
    }


R = _load_ramps()


def rc(name: str, idx: int) -> RGBA:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def from_ascii(rows: tuple[str, ...], legend: dict[str, RGBA]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    im = Image.new("RGBA", (w, h), CLEAR)
    px = im.load()
    assert px is not None
    for y, row in enumerate(rows):
        assert len(row) == w, f"Row {y} len {len(row)} != {w}"
        for x, ch in enumerate(row):
            px[x, y] = CLEAR if ch == "." else legend[ch]
    return im


def build_all_decals() -> list[tuple[str, str, Image.Image, RGBA]]:
    """Returns list of (slug, ko_name, image, preview_bg_rgba)."""
    out: list[tuple[str, str, Image.Image, RGBA]] = []

    # 1. decal-grass-rock-chips (32x16) — small pale limestone rock chips nestled in meadow tufts
    out.append((
        "decal-grass-rock-chips", "풀밭 바위조각",
        from_ascii((
            "................................",
            "......hH........................",
            ".....Hllm..........hH...........",
            "....gdlmdg........Hlm...........",
            ".....gggg.........dmdg..........",
            "...................gg....hH.....",
            "............hH..........Hllm....",
            "...........Hllm.........dlmdg...",
            "...hH......dlmdg.........ggg....",
            "..Hlm.......ggg.................",
            "..dmdg..............hH..........",
            "...gg..............Hllm.........",
            ".........hH........dlmdg........",
            "........Hlm.........ggg.........",
            "........dmdg....................",
            "................................",
        ), {
            "H": rc("cream", 4), "h": rc("stone", 6), "l": rc("stone", 5),
            "m": rc("stone", 4), "d": rc("stone", 2), "g": rc("lawn", 1),
        }),
        rc("lawn", 3),
    ))

    # 2. decal-rain-puddle (32x16) — reflective sky-blue rain puddle with soft muddy rim
    out.append((
        "decal-rain-puddle", "빗물 웅덩이",
        from_ascii((
            "................................",
            "................................",
            "........dddddd..................",
            ".....dddlllllllddd..............",
            "...ddllHHllllbbllldd............",
            "..dllHllllbbbbbbllbbdd..........",
            "..dlbbbbbbWWbbbbbllllbd...dddd..",
            "..dlbbbbbbbbllllbbbbbdd..dlllld.",
            "...ddbblllbbbbbbbbbbdd..dlHHlbd.",
            "....ddllbbbbbbbbbbddd...dlbbbdd.",
            "......ddddbbbbbbddd......dddd...",
            "..........dddddd................",
            "................................",
            "................................",
            "................................",
            "................................",
        ), {
            "d": rc("soil", 2), "b": rc("glass", 4), "l": rc("glass", 5),
            "H": rc("glass", 6), "W": rc("white", 6),
        }),
        rc("earth", 3),
    ))

    # 3. decal-mud-footprints (32x16) — wandering boot prints pressed into damp earth
    out.append((
        "decal-mud-footprints", "진흙 발자국",
        from_ascii((
            "................................",
            "................................",
            "....mm..........................",
            "...mddm...........mm............",
            "...mddm..........mddm...........",
            "....mm...........mddm...........",
            ".........mm.......mm.......mm...",
            "........mddm..............mddm..",
            "........mddm..............mddm..",
            ".........mm.......mm.......mm...",
            "...mm............mddm...........",
            "..mddm...........mddm...........",
            "..mddm............mm............",
            "...mm...........................",
            "................................",
            "................................",
        ), {
            "d": rc("soil", 1), "m": rc("soil", 2),
        }),
        rc("earth", 3),
    ))

    # 4. decal-sand-wind-ripples (32x16) — delicate sunlit desert sand wind-crests
    out.append((
        "decal-sand-wind-ripples", "모래 바람결",
        from_ascii((
            "................................",
            "................................",
            "......HHHHHH....................",
            "....HHllllllHH.........HHHHH....",
            "...dd........dd......HHlllllHH..",
            ".....................dd......dd.",
            "................................",
            "..........HHHHHHH...............",
            "........HHlllllllHH.............",
            ".......dd.........dd............",
            "................................",
            "...HHHHH..............HHHHHH....",
            ".HHlllllHH..........HHllllllHH..",
            ".dd......dd........dd........dd.",
            "................................",
            "................................",
        ), {
            "H": rc("cream", 5), "l": rc("cedar", 6), "d": rc("cedar", 3),
        }),
        rc("cedar", 5),
    ))

    # 5. decal-snow-drift-edge (32x16) — soft snowbank drift patch blending snow onto stone/grass
    out.append((
        "decal-snow-drift-edge", "눈더미 가장자리",
        from_ascii((
            "................................",
            "................................",
            ".......WWWWWW...................",
            ".....WWllllllWW.......WWWW......",
            "...WWllllllllllWW...WWllllWW....",
            "..WllllllWWllllllWWWllllllllW...",
            "..dllllllllllllllllllllllllld...",
            "...ddllllllmmmmlllllllllllldd...",
            ".....ddddddmmmmmmllllllllldd....",
            "...........ddddddmmmmmmmmdd.....",
            ".................dddddddd.......",
            "................................",
            "................................",
            "................................",
            "................................",
            "................................",
        ), {
            "W": rc("white", 6), "l": rc("coolwhite", 5),
            "m": rc("coolwhite", 4), "d": rc("tile", 5),
        }),
        rc("pavement", 3),
    ))

    # 6. decal-lava-crack-glow (32x16) — glowing volcanic magma floor fissure
    out.append((
        "decal-lava-crack-glow", "용암 균열불꽃",
        from_ascii((
            "................................",
            "................................",
            ".........kk.....................",
            "........krk..............kk.....",
            ".......krokk............krk.....",
            "......kroYrok..........krok.....",
            "...kkkroYYorokkk.....kkroYk.....",
            "..krroroYYYorrrkk...kroYrok.....",
            "...kkkrrorrrkkkrok.krrorkk......",
            "......kkkkkk...krokrrkkk........",
            "................krrkk...........",
            ".................kkk............",
            "................................",
            "................................",
            "................................",
            "................................",
        ), {
            "k": rc("kuro", 0), "r": rc("red", 3),
            "o": rc("orange", 4), "Y": rc("yellow", 5),
        }),
        rc("asphalt", 2),
    ))

    # 7. decal-water-weeds (32x16) — floating pond duckweed & slender green aquatic reeds
    out.append((
        "decal-water-weeds", "수초·부평초",
        from_ascii((
            "................................",
            "................................",
            "......ll...............l........",
            ".....lHHl.............lHl.......",
            "....dlHHld....ll.....dlHld......",
            ".....dddd....lHHl.....ddd.......",
            ".............dlld...............",
            "..ll..........dd..........ll....",
            ".lHHl....................lHHl...",
            ".dlld......lll...........dlld...",
            "..dd......lHHHl...........dd....",
            ".........dlHHHld................",
            "..........ddddd.................",
            "................................",
            "................................",
            "................................",
        ), {
            "H": rc("foliage", 5), "l": rc("foliage", 4), "d": rc("foliage", 2),
        }),
        rc("glass", 4),
    ))

    # 8. decal-stone-moss-crevice (32x16) — creeping emerald moss growing through stone cracks
    out.append((
        "decal-stone-moss-crevice", "이끼 틈새",
        from_ascii((
            "................................",
            "................................",
            ".......dd.......................",
            "......dmmdd.............dd......",
            "....ddmLLmdd...........dmmdd....",
            "...dmLLmmLmmd.........dmLLmd....",
            "....ddmmmdddmmdd.....ddmmdd.....",
            "......ddd...dmLmd.....ddd.......",
            "............dmLLmdd.............",
            "...dd........ddmmdd......dd.....",
            "..dmmdd........ddd......dmmdd...",
            "..dmLmd.................dmLmd...",
            "...ddd...................ddd....",
            "................................",
            "................................",
            "................................",
        ), {
            "d": rc("moss", 1), "m": rc("moss", 2), "L": rc("moss", 4),
        }),
        rc("stone", 5),
    ))

    # 9. decal-broken-roof-tiles (32x16) — shattered terracotta & slate roof tile shards
    out.append((
        "decal-broken-roof-tiles", "부서진 기와",
        from_ascii((
            "................................",
            "................................",
            ".....RRR........................",
            "....Rrrmd..........BBB..........",
            "....rrmd..........Bbbmd.........",
            ".....dd...........bbmd..........",
            "...................dd...........",
            "............RRR.........RR......",
            "...........Rrrmd.......Rrmd.....",
            "...BB......rrmd.........dd......",
            "..Bbmd......dd..................",
            "..bmd................BBB........",
            "...d................Bbbmd.......",
            ".....................ddd........",
            "................................",
            "................................",
        ), {
            "R": rc("rooftile", 5), "r": rc("rooftile", 4), "m": rc("rooftile", 2),
            "B": rc("kawara", 5), "b": rc("kawara", 4), "d": rc("stone", 1),
        }),
        rc("stone", 4),
    ))

    # 10. decal-shells-starfish (32x16) — pink starfish & ivory seashells on beach sand
    out.append((
        "decal-shells-starfish", "조개껍질·불가사리",
        from_ascii((
            "................................",
            "................................",
            ".......P........................",
            ".......P.............WW.........",
            "....PPpPpPP.........WccW........",
            ".....PpppP..........WccW........",
            ".....Pp.pP...........dd.........",
            "....P.....P.....................",
            "......................P.........",
            ".............WW......PpP........",
            "............WccW....PpppP.......",
            "............WccW.....P.P........",
            ".............dd.................",
            "................................",
            "................................",
            "................................",
        ), {
            "P": rc("pink", 4), "p": rc("pink", 3),
            "W": rc("white", 6), "c": rc("cream", 4), "d": rc("earth", 2),
        }),
        rc("straw", 4),
    ))

    # 11. decal-acorns-pinecones (16x16) — forest floor acorns & pinecones
    out.append((
        "decal-acorns-pinecones", "도토리·솔방울",
        from_ascii((
            "................",
            "................",
            "....cc..........",
            "...cCCc.........",
            "...cbbc....pp...",
            "....dd....pPPp..",
            "..........pPPp..",
            "...........pp...",
            ".....pp.........",
            "....pPPp........",
            "....pPPp...cc...",
            ".....pp...cCCc..",
            "..........cbbc..",
            "...........dd...",
            "................",
            "................",
        ), {
            "c": rc("wood", 2), "C": rc("wood", 4), "b": rc("cedar", 5),
            "p": rc("darkwood", 2), "P": rc("wood", 5), "d": rc("soil", 1),
        }),
        rc("foliage", 3),
    ))

    # 12. decal-yellow-dandelions (32x16) — cheerful bright yellow dandelion puffs in grass
    out.append((
        "decal-yellow-dandelions", "노란 민들레",
        from_ascii((
            "................................",
            "......YY........................",
            ".....YyyY.............YY........",
            ".....glmg............YyyY.......",
            "......gg......YY.....glmg.......",
            ".............YyyY.....gg....YY..",
            "....YY.......glmg..........YyyY.",
            "...YyyY.......gg...........glmg.",
            "...glmg.............YY......gg..",
            "....gg.............YyyY.........",
            "..........YY.......glmg.........",
            ".........YyyY.......gg..........",
            ".........glmg...................",
            "..........gg....................",
            "................................",
            "................................",
        ), {
            "Y": rc("yellow", 5), "y": rc("yellow", 4),
            "l": rc("lawn", 4), "m": rc("lawn", 3), "g": rc("lawn", 1),
        }),
        rc("lawn", 3),
    ))

    # 13. decal-red-poppies (32x16) — vivid scarlet highland wild poppies in meadow grass
    out.append((
        "decal-red-poppies", "붉은 양귀비",
        from_ascii((
            "................................",
            ".....RR.........................",
            "....RdkR..............RR........",
            "....glmg.............RdkR.......",
            ".....gg......RR......glmg.......",
            "............RdkR......gg....RR..",
            "...RR.......glmg...........RdkR.",
            "..RdkR.......gg............glmg.",
            "..glmg..............RR......gg..",
            "...gg..............RdkR.........",
            "..........RR.......glmg.........",
            ".........RdkR.......gg..........",
            ".........glmg...................",
            "..........gg....................",
            "................................",
            "................................",
        ), {
            "R": rc("red", 4), "d": rc("red", 3), "k": rc("maple", 0),
            "l": rc("lawn", 4), "m": rc("lawn", 3), "g": rc("lawn", 1),
        }),
        rc("lawn", 3),
    ))

    # 14. decal-ancient-rune-carving (32x16) — weathered ancient Sheikah/Hyrule floor rune engraving
    out.append((
        "decal-ancient-rune-carving", "고대 룬각인",
        from_ascii((
            "................................",
            "................................",
            "........dddddddddddddddd........",
            "......ddccccccccccccccccdd......",
            ".....dc..................cd.....",
            "....dc....ddccCCCCccdd....cd....",
            "....dc...dc..cCWWCc..cd...cd....",
            "....dc...dc..cWCCWc..cd...cd....",
            "....dc...dc..cCWWCc..cd...cd....",
            "....dc....ddccCCCCccdd....cd....",
            ".....dc..................cd.....",
            "......ddccccccccccccccccdd......",
            "........dddddddddddddddd........",
            "................................",
            "................................",
            "................................",
        ), {
            "d": rc("tile", 1), "c": rc("glass", 4),
            "C": rc("glass", 5), "W": rc("glass", 6),
        }),
        rc("stone", 4),
    ))

    # 15. decal-stepping-stones (32x16) — flat rounded garden/river stepping stones
    out.append((
        "decal-stepping-stones", "징검다리 돌",
        from_ascii((
            "................................",
            "................................",
            ".....HHHHH......................",
            "...HHlllllHH...........HHHH.....",
            "..HlllllllllH........HHllllHH...",
            "..mlllllllllm.......HllllllllH..",
            "...mmmmmmmmm........mllllllllm..",
            "....ddddddd..........mmmmmmmm...",
            ".............HHHHH....dddddd....",
            "...........HHlllllHH............",
            "..........HlllllllllH...........",
            "..........mlllllllllm...........",
            "...........mmmmmmmmm............",
            "............ddddddd.............",
            "................................",
            "................................",
        ), {
            "H": rc("stone", 6), "l": rc("stone", 5),
            "m": rc("stone", 3), "d": rc("stone", 1),
        }),
        rc("lawn", 3),
    ))

    # 16. decal-hill-slope-shadow (32x16) — airy dithered cliff/hill base ambient occlusion shadow patch
    out.append((
        "decal-hill-slope-shadow", "언덕 사면 그림자",
        from_ascii((
            "................................",
            "................................",
            "....s...s...s...s...s...s...s...",
            "..s.s.s.s.s.s.s.s.s.s.s.s.s.s...",
            ".s.d.s.d.s.d.s.d.s.d.s.d.s.d.s..",
            "..s.d.s.d.s.d.s.d.s.d.s.d.s.s...",
            "...s.s.s.s.s.s.s.s.s.s.s.s.s....",
            ".....s...s...s...s...s...s......",
            "................................",
            "................................",
            "................................",
            "................................",
            "................................",
            "................................",
            "................................",
            "................................",
        ), {
            "d": rc("stone", 1), "s": rc("stone", 2),
        }),
        rc("lawn", 3),
    ))

    assert len(out) == 16, f"Expected 16 decals, got {len(out)}"
    return out


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    DECALS_DIR.mkdir(parents=True, exist_ok=True)
    QA_OUT_DIR.mkdir(parents=True, exist_ok=True)

    decals = build_all_decals()
    for slug, ko, im, _bg in decals:
        p = DECALS_DIR / f"{slug}.png"
        im.save(p, optimize=True)
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        assert rep.ok, f"verify_sprite failed for {slug}: {rep.errors}"
        print(f"[decals] {slug:28s} ({ko}) {im.width}x{im.height} OK")

    # Render 4x visual QA contact sheet (4 cols x 4 rows) over matching ground swatches
    scale = 4
    cw, ch = 32 * scale, 16 * scale
    pad, hdr = 14, 20
    cols_n = 4
    rows_n = math.ceil(len(decals) / cols_n)
    sheet = Image.new(
        "RGBA",
        (pad + cols_n * (cw + pad), pad + rows_n * (ch + hdr + pad)),
        (26, 28, 36, 255),
    )
    draw = ImageDraw.Draw(sheet)
    for i, (slug, _ko, im, bg) in enumerate(decals):
        cx, cy = i % cols_n, i // cols_n
        ox = pad + cx * (cw + pad)
        oy = pad + cy * (ch + hdr + pad)
        draw.text((ox, oy), slug.replace("decal-", ""), fill=(235, 238, 245, 255))
        cell_bg = Image.new("RGBA", (32, 16), bg)
        cell_bg.alpha_composite(im, ((32 - im.width) // 2, 0))
        sheet.paste(cell_bg.resize((cw, ch), Image.Resampling.NEAREST), (ox, oy + hdr))

    qa_path = QA_OUT_DIR / "wf_decals_16_new_4x.png"
    sheet.save(qa_path, optimize=True)
    print(f"[decals] ALL 16 decals DONE! QA sheet: {qa_path}")


if __name__ == "__main__":
    main()
