#!/usr/bin/env python3
"""Pack F Batch 8 — 4 Medieval / Ancient Stone & Timber Accent Props (object-gen-v2).

Generates and verifies:
  1. iron-brazier   (16x32, 1x2)
  2. mossy-obelisk  (16x48, 1x3)
  3. ruined-pillar  (16x32, 1x2)
  4. wood-signpost  (16x32, 1x2)

All pixels are strictly locked to harness/object-gen-v2/palettes/fable-city.json
with binary alpha (0 or 255) and zero pure #000000 pixels.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_ROOT = (
    ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_f_props"
)
QA_SHEET_PATH = OUT_ROOT / "_qa_b8_4x.png"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


def _render_grid(
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
    expected_size: tuple[int, int],
    slug: str,
) -> Image.Image:
    ew, eh = expected_size
    if len(rows) != eh:
        raise ValueError(f"{slug}: expected {eh} rows, got {len(rows)}")
    im = Image.new("RGBA", (ew, eh), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        if len(row) != ew:
            raise ValueError(
                f"{slug} row {y}: expected width {ew}, got {len(row)} ({row!r})"
            )
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in cmap:
                raise KeyError(f"{slug} ({x},{y}): unknown token {ch!r}")
            px[x, y] = cmap[ch]
    return im


def build_iron_brazier(
    ramps: dict[str, list[tuple[int, int, int, int]]]
) -> Image.Image:
    cmap = {
        "s": ramps["asphalt"][0],
        "z": ramps["asphalt"][1],
        "K": ramps["kuro"][0],
        "k": ramps["kuro"][1],
        "i": ramps["kuro"][2],
        "m": ramps["kuro"][3],
        "M": ramps["kuro"][4],
        "L": ramps["steel"][4],
        "H": ramps["steel"][5],
        "W": ramps["steel"][6],
        "w": ramps["brick"][2],
        "c": ramps["darkwood"][1],
        "b": ramps["brick"][1],
        "r": ramps["red"][2],
        "R": ramps["red"][3],
        "v": ramps["red"][4],
        "o": ramps["orange"][3],
        "O": ramps["orange"][4],
        "g": ramps["orange"][5],
        "y": ramps["yellow"][4],
        "Y": ramps["yellow"][5],
    }
    rows = [
        ".......r........",
        "......rRr..r....",
        "....r.RvR.......",
        "......voO.rR....",
        "....r.oOy.Rv....",
        "....RvoOgyvo....",
        "...rRogyYyoOr...",
        "...RvoyYYgyOv...",
        "...RoOyYYYyoOR..",
        "..HvoOgyYYgyovk.",
        "..LwoyYYYYgyowK.",
        ".KLcbryYYyrobcKk",
        ".KMcRbcoyocbrcik",
        ".KLwcbRoorcbcwKk",
        ".KmHLMWLMLMHmikK",
        "..KkmLHMmMimikK.",
        "..KmLmKMLmMimK..",
        "...KMLiKMLmik...",
        "...KkMmKMLikK...",
        "...KLMkKHMmkK...",
        "..KLM..KLM.kmK..",
        "..KLm..KLM.kik..",
        "..KLm.KmHMmkik..",
        ".KLMmkKWHMimkik.",
        ".KLM..kKLMk.kik.",
        ".KLm...KLM..kik.",
        "KHLm...KLM..kikK",
        "KmkLm.sKWHMskikK",
        ".KHLKssKLMkssKik",
        "..sszssKWHMssKkz",
        "...zzzzsKKKsszz.",
        ".......zzzzzz...",
    ]
    return _render_grid(rows, cmap, (16, 32), "iron-brazier")


def build_mossy_obelisk(
    ramps: dict[str, list[tuple[int, int, int, int]]]
) -> Image.Image:
    cmap = {
        "s": ramps["asphalt"][0],
        "z": ramps["asphalt"][1],
        "K": ramps["stone"][0],
        "k": ramps["pavement"][1],
        "d": ramps["pavement"][2],
        "g": ramps["pavement"][3],
        "G": ramps["pavement"][4],
        "P": ramps["pavement"][5],
        "C": ramps["concrete"][5],
        "H": ramps["concrete"][6],
        "w": ramps["stone"][3],
        "t": ramps["teal"][1],
        "T": ramps["teal"][2],
        "r": ramps["teal"][3],
        "R": ramps["teal"][4],
        "A": ramps["teal"][5],
        "Q": ramps["glass"][6],
        "b": ramps["glass"][4],
        "f": ramps["foliage"][1],
        "m": ramps["moss"][1],
        "M": ramps["moss"][2],
        "v": ramps["moss"][3],
        "V": ramps["moss"][4],
    }
    rows = [
        "................",
        ".......HK.......",
        "......HCPK......",
        "......HPgK......",
        ".....HCPCdK.....",
        ".....HPQRCkK....",
        "....KHPrbCdK....",
        "....KCPGPgdkK...",
        "....KHPwPGdkK...",
        "....KddggddkK...",
        "....KvVCHPCkK...",
        "....KfmPGPCdK...",
        "....KCPtRbCdK...",
        "....KPTRQACtK...",
        "....KGbAQrCTK...",
        "....KPwTRbCdK...",
        "....KCPGrPCkK...",
        "....KdgddgdkK...",
        "....KHPCPGCdK...",
        "....KPGtRACdK...",
        "....KCPAQbCTK...",
        "...KKGTRQrCdkK..",
        "...KCPwbTACdkK..",
        "...KPvVTrGCtkK..",
        "...KmMVfPGCdkK..",
        "...KfmddggddkK..",
        "...KCHPGPPCdkK..",
        "...KPGtRAbCdkK..",
        "...KCPTRQACTkK..",
        "...KGPbQrTCrkK..",
        "...KCPTRbGCdkK..",
        "...KPGwGPvCdkK..",
        "...KvMPGwMvdkK..",
        "...KmMVPGmMmkK..",
        "...KfmMfGfmkkK..",
        "..KCHHVvCHPCdK..",
        "..KPPmMVPGPCdkK.",
        "..KCGfmfGwGCdkK.",
        "..KPGwGGPGPCdkK.",
        "..KddgggggddkkK.",
        ".KCHHPPCCPPCgdK.",
        ".KCPPGvVPGPCdkK.",
        ".KCGwGmMKPGCdkKz",
        ".KPGgGfmCPwCdkKs",
        ".KddggddggddkkKs",
        ".KKKKKKKKKKKKKss",
        "..sssssssssssssz",
        "....zzzzzzzzzzz.",
    ]
    return _render_grid(rows, cmap, (16, 48), "mossy-obelisk")


def build_ruined_pillar(
    ramps: dict[str, list[tuple[int, int, int, int]]]
) -> Image.Image:
    cmap = {
        "s": ramps["asphalt"][0],
        "z": ramps["asphalt"][1],
        "K": ramps["stone"][0],
        "k": ramps["stone"][1],
        "d": ramps["stone"][2],
        "g": ramps["stone"][3],
        "a": ramps["cream"][2],
        "m": ramps["stone"][5],
        "c": ramps["cream"][4],
        "C": ramps["cream"][5],
        "H": ramps["cream"][6],
        "W": ramps["white"][6],
        "f": ramps["foliage"][1],
        "v": ramps["foliage"][3],
        "M": ramps["moss"][3],
        "V": ramps["moss"][4],
    }
    rows = [
        "................",
        "................",
        ".....KH.........",
        "....KWHCK.......",
        "...KWHcgCK......",
        "...KHCgdHCK.....",
        "...KHcgmVcKk....",
        "...KWHdMvgdKk...",
        "...KHaWHgmcdkK..",
        "...kHaWcgHdgkK..",
        "...kHaWgcCdmkK..",
        "...kHaWgcCdmkK..",
        "...kHaWgcCdmkK..",
        "...kHaWgcVMmkK..",
        "...kHaWgMVfmkK..",
        "...kdaagmvfdkK..",
        "...kHaWHMVgmkK..",
        "...kHaWMvfdmkK..",
        "...kHaMvfcCmkK..",
        "...kHMVfgcCmkK..",
        "...kHvfgccgmkK..",
        "...kHagaccdgkK..",
        "..kCHWCCCcmgdkK.",
        "..KccCCmmggdkkK.",
        "..KkkddgggddkkK.",
        "..KWHHHCCCmmdkK.",
        "..KHCccMvCmgdkK.",
        ".KHccgmfvcmkWHCK",
        "KWHcKddggddKcgdk",
        "KgdKssKKKKKKsKKs",
        ".KKsssszzzzssssz",
        "....zzzz..zzzzz.",
    ]
    return _render_grid(rows, cmap, (16, 32), "ruined-pillar")


def build_wood_signpost(
    ramps: dict[str, list[tuple[int, int, int, int]]]
) -> Image.Image:
    cmap = {
        "s": ramps["asphalt"][0],
        "z": ramps["asphalt"][1],
        "K": ramps["darkwood"][0],
        "k": ramps["darkwood"][1],
        "d": ramps["darkwood"][2],
        "w": ramps["wood"][3],
        "W": ramps["wood"][4],
        "p": ramps["wood"][5],
        "c": ramps["cedar"][4],
        "C": ramps["cedar"][5],
        "H": ramps["cedar"][6],
        "a": ramps["cha"][4],
        "A": ramps["cha"][6],
        "N": ramps["steel"][5],
        "n": ramps["kuro"][1],
        "Y": ramps["yellow"][5],
        "O": ramps["orange"][4],
        "E": ramps["cream"][5],
        "R": ramps["red"][4],
        "r": ramps["red"][2],
        "g": ramps["pavement"][1],
        "G": ramps["pavement"][3],
        "P": ramps["pavement"][5],
        "S": ramps["concrete"][5],
        "f": ramps["foliage"][2],
        "m": ramps["moss"][2],
        "v": ramps["moss"][4],
    }
    rows = [
        "................",
        "......kHK.......",
        ".....kHCHK......",
        ".....kCpvmK.....",
        "......kCwK......",
        "...kHCCCCCCCCK..",
        "..kHCpcNpWcpKd..",
        ".kHCYOwpnWEpK...",
        "kHCOOwwpNWwKd...",
        ".kKpWpwnpEWpK...",
        "..kKwwWppwwWKd..",
        "...kkkkkkkkkkK..",
        "......kddK......",
        "..kAAAAAAAAAK...",
        "..kdpaWNapaaAK..",
        "...kdaEnaWRRaAK.",
        "....kdwNpaErRaAK",
        "...kdaEnwwrraWK.",
        "..kdpawwaawwWK..",
        "..kKKKKKKKKKK...",
        "......kddK......",
        "......kCpK......",
        "......kCWK......",
        ".....kkCpKk.....",
        "....kCWCwWdk....",
        "...kPSGkCwmPGk..",
        "..kPSGGvmfPSPGk.",
        "..kGggPSPGgGGgk.",
        ".kPSGgPGGgmvGgkz",
        ".kGggkGGGgmfggks",
        "..kkksskkkkkkssz",
        ".....zzzzzzzzzz.",
    ]
    return _render_grid(rows, cmap, (16, 32), "wood-signpost")


def save_qa_sheet(paths: list[Path], out_path: Path, scale: int = 4) -> None:
    cell_w, cell_h = 156, 250
    canvas = Image.new("RGBA", (cell_w * len(paths), cell_h), (28, 32, 42, 255))
    draw = ImageDraw.Draw(canvas)
    for idx, p in enumerate(paths):
        x0 = idx * cell_w
        draw.rectangle(
            [x0 + 6, 24, x0 + cell_w - 6, cell_h - 6],
            fill=(54, 60, 74, 255),
            outline=(86, 94, 114, 255),
        )
        # Checkerboard sub-stage so dark outlines & cast shadows read clearly
        stage_x0, stage_y0 = x0 + 12, 30
        stage_x1, stage_y1 = x0 + cell_w - 12, cell_h - 12
        tile_chk = 8
        for cy in range(stage_y0, stage_y1, tile_chk):
            for cx in range(stage_x0, stage_x1, tile_chk):
                even = ((cx - stage_x0) // tile_chk + (cy - stage_y0) // tile_chk) % 2 == 0
                c = (68, 74, 88, 255) if even else (58, 64, 78, 255)
                draw.rectangle(
                    [cx, cy, min(cx + tile_chk - 1, stage_x1), min(cy + tile_chk - 1, stage_y1)],
                    fill=c,
                )
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 8, 6), f"{p.stem} ({w}x{h})", fill=(235, 240, 248, 255))
        up = im.resize((w * scale, h * scale), Image.NEAREST)
        px = x0 + (cell_w - up.width) // 2
        py = stage_y0 + ((stage_y1 - stage_y0) - up.height) // 2
        canvas.alpha_composite(up, (px, py))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def main() -> int:
    ramps = _load_ramps()
    allowed = load_palette(PALETTE_PATH)

    builders = [
        ("iron-brazier", build_iron_brazier),
        ("mossy-obelisk", build_mossy_obelisk),
        ("ruined-pillar", build_ruined_pillar),
        ("wood-signpost", build_wood_signpost),
    ]

    written: list[Path] = []
    all_ok = True
    for slug, fn in builders:
        im = fn(ramps)
        out_png = OUT_ROOT / slug / f"{slug}.png"
        out_png.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_png)
        written.append(out_png)

        rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"[{status}] {slug}: size={rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels} colors={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels}"
        )
        if not rep.ok:
            all_ok = False

    save_qa_sheet(written, QA_SHEET_PATH, scale=4)
    print(f"QA sheet: {QA_SHEET_PATH}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
