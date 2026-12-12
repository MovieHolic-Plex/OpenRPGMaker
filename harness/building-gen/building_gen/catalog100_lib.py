"""Shared 2-Layer Modular Catalog100 Builder & Assistant Metadata Contract.

Used by all 10 Carbon Medium category builders (`scripts/content/beodeul-bgen-v1/catalog100/*.py`)
and the unified bundler (`bake_catalog100.py`) so all 100 building types share:
- One unified part resolver across `parts/`, `parts_v2/`, `modular_styles/*/parts/`,
  `arch_types/*/parts/`, and local pack `parts/`.
- Strict locked Beodeul 91-color palette validation (pv=0, av=0, #000000=0px).
- True 2-layer RPG Maker cell compilation (lower=intact base, upper=transparent overlays,
  0px diff vs flat) + separate 4-frame animated door event specs.
- Exact `src/project/kitTier.ts` assistant metadata contract (`tier:`, `cat:`, `interior:`,
  `parts:[{kind:"entrance"}]`, `access:[{dx,dy}]`, Korean+English search tags).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from .assemble import _expand_macro
from .combinator import LayeredTileAtlas, OVERLAY_ONLY_ROLES
from .palette import TILE_SIZE

REPO = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO / "tiledata/beodeul-city/bgen-v1"
PAL_PATH = REPO / "harness/building-gen/palettes/beodeul-city.json"
GRASS_PATH = Path("/home/main/.t3/userdata/providers/antigravity/1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/pilot-modular/grass_tile.png")
HERO_PATH = Path("/home/main/.t3/userdata/providers/antigravity/1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/pilot-v2/hero_24x32.png")

_PAL_DOC = json.loads(PAL_PATH.read_text(encoding="utf-8"))
ALLOWED_RGB: set[tuple[int, int, int]] = set()
for _ramp in _PAL_DOC["ramps"].values():
    for _hx in _ramp:
        _h = _hx.lstrip("#")
        ALLOWED_RGB.add((int(_h[0:2], 16), int(_h[2:4], 16), int(_h[4:6], 16)))


def pal_color(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ALLOWED_RGB, f"Color {hx} not in locked beodeul-city.json palette!"
    return (*t, 255)


def verify_part_png(im: Image.Image, label: str = "part", *, max_dark0_ratio: float = 0.28) -> dict[str, Any]:
    """Validate 16px grid, binary alpha, zero #000000, pv=0 against beodeul-city.json."""
    arr = np.asarray(im.convert("RGBA"))
    h, w, _ = arr.shape
    assert h % 16 == 0 and w % 16 == 0, f"{label}: size {w}x{h} not multiple of 16"
    alphas = set(np.unique(arr[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{label}: semi-transparent alpha {alphas}"
    mask = arr[:, :, 3] == 255
    opaque_px = int(mask.sum())
    if opaque_px > 0:
        uniq = set(map(tuple, arr[mask, :3].tolist()))
        assert (0, 0, 0) not in uniq, f"{label}: pure #000000 forbidden"
        bad = uniq - ALLOWED_RGB
        assert not bad, f"{label}: palette violations {list(bad)[:5]}"
        # Darkest interior ratio check (informational unless wall/roof)
        darkest = (arr[mask, 0].astype(int) + arr[mask, 1].astype(int) + arr[mask, 2].astype(int)) < 60
        dark0_ratio = float(darkest.mean())
    else:
        dark0_ratio = 0.0
    return {"w": w // 16, "h": h // 16, "opaquePx": opaque_px, "dark0Ratio": round(dark0_ratio, 4)}


def save_verified_part(im: Image.Image, out_path: Path, *, check_dark0: bool = False) -> Path:
    info = verify_part_png(im, out_path.name)
    if check_dark0:
        assert info["dark0Ratio"] <= 0.28, f"{out_path.name}: dark0Ratio={info['dark0Ratio']} > 0.28"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGBA").save(out_path)
    return out_path


def compute_kit_tier(width: int, height: int, door_count: int) -> str:
    """Exact mirror of `src/project/kitTier.ts`: area = width * height / doors."""
    area = (width * height) / max(1, door_count)
    if area >= 150:
        return "xlarge"
    if area >= 72:
        return "large"
    if area >= 40:
        return "medium"
    return "small"


class UnifiedPartLibrary:
    """Loads ALL verified Beodeul 16px modular parts from v1, v2, 4 style packs, 10 arch packs, and extra dirs."""

    def __init__(self, extra_part_dirs: list[Path] | None = None) -> None:
        self.part_paths: dict[str, Path] = {}
        self.part_images: dict[str, Image.Image] = {}
        self.part_roles: dict[str, str] = {}
        self.part_cells: dict[str, list[list[tuple[Image.Image, bool] | None]]] = {}

        # Load in priority order (later overrides earlier if duplicate basename; pack-specific dirs win!)
        search_dirs: list[Path] = [
            BGEN_ROOT / "parts",
            BGEN_ROOT / "parts_v2",
        ]
        for group in ("modular_styles", "arch_types"):
            gdir = BGEN_ROOT / group
            if gdir.is_dir():
                for sub in sorted(gdir.iterdir()):
                    pdir = sub / "parts"
                    if pdir.is_dir():
                        search_dirs.append(pdir)
        # Auto-load all catalog packs (cat01..cat79).
        c100_dir = BGEN_ROOT / "catalog100"
        if c100_dir.is_dir():
            for sub in sorted(c100_dir.iterdir()):
                if sub.name[:5] in {f"cat{i:02d}" for i in range(1, 80)}:
                    pdir = sub / "parts"
                    if pdir.is_dir():
                        search_dirs.append(pdir)
        for d in (extra_part_dirs or []):
            if d.is_dir():
                search_dirs.append(d)

        for d in search_dirs:
            for fp in sorted(d.glob("*.png")):
                pid = fp.stem
                if pid.endswith("_strip"):
                    continue  # animation strips are loaded separately via load_door_strip
                self.register_file(pid, fp)

    def _infer_role(self, pid: str) -> str:
        lo = pid.lower()
        if "tower_base" in lo or "wall_" in lo or "roof_" in lo or "gable_" in lo or "porch" in lo or "deck" in lo:
            return "structural"
        if "_ao_" in lo or "ao_seam" in lo or "shadow" in lo:
            return "ao_shadow"
        if lo.startswith("cavity_") or lo.endswith("_cavity") or "_door_cavity" in lo or "_cavity_1x2" in lo or "_cavity_2x2" in lo:
            return "door_cavity"
        if "win_" in lo or "_win_" in lo or lo.endswith("_win"):
            return "window"
        if "banner" in lo or "lantern" in lo or "sign" in lo or "ivy" in lo or "ladder" in lo or "addon" in lo or "vane" in lo or "crane" in lo or "flower_border" in lo:
            return "prop_addon"
        if "chimney" in lo:
            return "chimney_topdown"
        if "crown" in lo or "dome" in lo or "cupola" in lo or "finial" in lo:
            return "crown"
        if "skybridge" in lo:
            return "skybridge"
        if "arcade" in lo:
            return "arcade_bay"
        return "structural"

    def register_file(self, pid: str, fp: Path, role: str | None = None) -> None:
        im = Image.open(fp).convert("RGBA")
        if im.width % TILE_SIZE != 0 or im.height % TILE_SIZE != 0:
            return
        self.part_paths[pid] = fp
        self.part_images[pid] = im
        self.part_roles[pid] = role or self._infer_role(pid)
        arr = np.asarray(im)
        w, h = im.width // TILE_SIZE, im.height // TILE_SIZE
        grid: list[list[tuple[Image.Image, bool] | None]] = []
        for ry in range(h):
            row: list[tuple[Image.Image, bool] | None] = []
            for rx in range(w):
                sub = arr[ry * TILE_SIZE : (ry + 1) * TILE_SIZE, rx * TILE_SIZE : (rx + 1) * TILE_SIZE]
                if not sub[:, :, 3].any():
                    row.append(None)
                else:
                    opaque = bool((sub[:, :, 3] == 255).all())
                    cell_im = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
                    row.append((cell_im, opaque))
            grid.append(row)
        self.part_cells[pid] = grid

    def load_door_strip(self, strip_name: str) -> Image.Image:
        fp = BGEN_ROOT / "parts_v2" / f"{strip_name}.png"
        if not fp.is_file():
            raise FileNotFoundError(f"Missing door strip: {fp}")
        return Image.open(fp).convert("RGBA")

    def compile_building(
        self,
        spec: dict[str, Any],
        atlas: LayeredTileAtlas,
        *,
        render_images: bool = True,
    ) -> dict[str, Any]:
        """Compile a building recipe dict into 2-layer rows + rendered images + strict checks."""
        tw, th = int(spec["width"]), int(spec["height"])
        bid = str(spec["id"])
        expanded: list[dict[str, Any]] = []
        for op in spec["stamps"]:
            expanded.extend(_expand_macro(op))

        # C_NO_OPENING_OVERLAP check on windows + door cavities
        opening_boxes: list[tuple[str, int, int, int, int]] = []
        for st in expanded:
            pid = str(st["part"])
            if pid not in self.part_images:
                raise KeyError(f"{bid}: unknown part '{pid}'")
            role = self.part_roles[pid]
            if role in ("window", "door_cavity"):
                im = self.part_images[pid]
                sx, sy = int(st["x"]), int(st["y"])
                pw, ph = im.width // TILE_SIZE, im.height // TILE_SIZE
                opening_boxes.append((pid, sx, sy, sx + pw, sy + ph))
        for i in range(len(opening_boxes)):
            p1, x1a, y1a, x1b, y1b = opening_boxes[i]
            for j in range(i + 1, len(opening_boxes)):
                p2, x2a, y2a, x2b, y2b = opening_boxes[j]
                if not (x1b <= x2a or x2b <= x1a or y1b <= y2a or y2b <= y1a):
                    raise ValueError(f"{bid}: opening overlap {p1}({x1a},{y1a}-{x1b},{y1b}) vs {p2}({x2a},{y2a}-{x2b},{y2b})")

        stacks: list[list[list[tuple[str, str, Image.Image, bool]]]] = [[[] for _ in range(tw)] for _ in range(th)]
        for st in expanded:
            pid = str(st["part"])
            sx, sy = int(st["x"]), int(st["y"])
            cells = self.part_cells[pid]
            role = self.part_roles[pid]
            for dy, rcells in enumerate(cells):
                gy = sy + dy
                if not (0 <= gy < th):
                    continue
                for dx, entry in enumerate(rcells):
                    gx = sx + dx
                    if not (0 <= gx < tw) or entry is None:
                        continue
                    cim, opaque = entry
                    stacks[gy][gx].append((pid, role, cim, opaque))

        rows: list[dict[str, list[int]]] = []
        lo_im = Image.new("RGBA", (tw * TILE_SIZE, th * TILE_SIZE), (0, 0, 0, 0)) if render_images else Image.new("RGBA", (1, 1))
        up_im = Image.new("RGBA", (tw * TILE_SIZE, th * TILE_SIZE), (0, 0, 0, 0)) if render_images else Image.new("RGBA", (1, 1))
        fl_im = Image.new("RGBA", (tw * TILE_SIZE, th * TILE_SIZE), (0, 0, 0, 0)) if render_images else Image.new("RGBA", (1, 1))
        dual_cells = 0

        for gy in range(th):
            lo_r = [-1] * tw
            up_r = [-1] * tw
            for gx in range(tw):
                stack = stacks[gy][gx]
                if not stack:
                    continue
                if render_images:
                    fc = Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
                    for _p, _r, cim, _op in stack:
                        fc.alpha_composite(cim)
                    fl_im.paste(fc, (gx * TILE_SIZE, gy * TILE_SIZE))

                top_op = -1
                for idx, (_p, _r, _c, is_op) in enumerate(stack):
                    if is_op:
                        top_op = idx
                if top_op >= 0:
                    bp, br, bim, _ = stack[top_op]
                    above = stack[top_op + 1 :]
                    if not above:
                        if br in OVERLAY_ONLY_ROLES:
                            up_r[gx] = atlas.intern(bim, "upper", bp)
                            if render_images:
                                up_im.paste(bim, (gx * TILE_SIZE, gy * TILE_SIZE))
                        else:
                            lo_r[gx] = atlas.intern(bim, "lower", bp)
                            if render_images:
                                lo_im.paste(bim, (gx * TILE_SIZE, gy * TILE_SIZE))
                    else:
                        lo_r[gx] = atlas.intern(bim, "lower", bp)
                        dual_cells += 1
                        if render_images:
                            lo_im.paste(bim, (gx * TILE_SIZE, gy * TILE_SIZE))
                        if len(above) == 1:
                            op_id, _or, oim, _ = above[0]
                            up_r[gx] = atlas.intern(oim, "upper", op_id)
                            if render_images:
                                up_im.paste(oim, (gx * TILE_SIZE, gy * TILE_SIZE))
                        else:
                            comp = Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
                            names = []
                            for op_id, _or, oim, _ in above:
                                comp.alpha_composite(oim)
                                names.append(op_id)
                            up_r[gx] = atlas.intern(comp, "upper", "+".join(names), is_composite=True)
                            if render_images:
                                up_im.paste(comp, (gx * TILE_SIZE, gy * TILE_SIZE))
                else:
                    if len(stack) == 1:
                        pid, _r, cim, _ = stack[0]
                        up_r[gx] = atlas.intern(cim, "upper", pid)
                        if render_images:
                            up_im.paste(cim, (gx * TILE_SIZE, gy * TILE_SIZE))
                    else:
                        comp = Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
                        names = []
                        for pid, _r, cim, _ in stack:
                            comp.alpha_composite(cim)
                            names.append(pid)
                        up_r[gx] = atlas.intern(comp, "upper", "+".join(names), is_composite=True)
                        if render_images:
                            up_im.paste(comp, (gx * TILE_SIZE, gy * TILE_SIZE))
            rows.append({"tiles": lo_r, "upperTiles": up_r})

        cavity_im = Image.new("RGBA", (1, 1))
        closed_im = Image.new("RGBA", (1, 1))
        pdiff = 0
        if render_images:
            cavity_im = lo_im.copy()
            cavity_im.alpha_composite(up_im)
            diff = np.abs(np.asarray(cavity_im, dtype=np.int16) - np.asarray(fl_im, dtype=np.int16))
            pdiff = int((diff.sum(axis=2) > 0).sum())
            assert pdiff == 0, f"{bid}: 2-layer pixel diff vs flat = {pdiff}"
            closed_im = cavity_im.copy()
            for dev in spec.get("doorEvents") or []:
                f0 = self.part_images.get(dev.get("doorClosed", ""))
                if f0 is not None:
                    closed_im.alpha_composite(f0, (int(dev["x"]) * TILE_SIZE, int(dev["y"]) * TILE_SIZE))

        return {
            "rows": rows,
            "dualCells": dual_cells,
            "pixelDiff": pdiff,
            "cavityImage": cavity_im,
            "closedImage": closed_im,
        }


def render_on_grass_with_hero(
    im: Image.Image,
    door_events: list[dict[str, Any]],
    *,
    pad_x: int = 10,
    pad_top: int = 8,
    pad_bot: int = 18,
) -> Image.Image:
    grass = Image.open(GRASS_PATH).convert("RGBA")
    hero = Image.open(HERO_PATH).convert("RGBA")
    w, h = im.width + pad_x * 2, im.height + pad_top + pad_bot
    bg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            bg.paste(grass, (x, y))
    bg.alpha_composite(im, (pad_x, pad_top))
    if door_events:
        d = door_events[0]
        cx = pad_x + int(d["x"]) * 16 + (int(d["w"]) * 16) // 2 + 16
        bot = pad_top + (int(d["y"]) + int(d["h"])) * 16
        bg.alpha_composite(hero, (min(w - 24, max(0, cx - 12)), min(h - 32, bot - 16)))
    return bg


def emit_pack_outputs(
    pack_slug: str,
    pack_title: str,
    out_dir: Path,
    buildings: list[dict[str, Any]],
    lib: UnifiedPartLibrary,
    *,
    featured_gif_index: int = 0,
) -> dict[str, Any]:
    """Compile all 10 types, validate pv/overlap/2-layer, render previews + QA sheet + GIF + pack_spec.json."""
    out_dir.mkdir(parents=True, exist_ok=True)
    prev_dir = out_dir / "previews"
    prev_dir.mkdir(parents=True, exist_ok=True)

    atlas = LayeredTileAtlas()
    compiled_entries: list[dict[str, Any]] = []
    qa_thumbs: list[tuple[str, str, Image.Image]] = []

    for idx, b in enumerate(buildings):
        res = lib.compile_building(b, atlas, render_images=True)
        # Verify final rendered image against locked palette
        verify_part_png(res["closedImage"], f"{b['id']}:closed")
        doors = b.get("doorEvents") or []
        tier = compute_kit_tier(int(b["width"]), int(b["height"]), len(doors))
        b_out = dict(b)
        b_out["tier"] = tier
        # Ensure assistant-required `parts` and `access` are populated
        if "parts" not in b_out:
            b_out["parts"] = [
                {"id": "door" if di == 0 else f"door_{di+1}", "kind": "entrance", "dx": int(d["x"]), "dy": int(d["y"]) + int(d["h"]) - 1, "w": int(d["w"]), "h": 1, "note": "출입구"}
                for di, d in enumerate(doors)
            ]
        if "access" not in b_out:
            b_out["access"] = [
                {"dx": int(d["x"]) + int(d["w"]) // 2, "dy": int(d["y"]) + int(d["h"])}
                for d in doors
            ]
        b_out["dualCells"] = res["dualCells"]
        b_out["pixelDiff"] = res["pixelDiff"]

        scene = render_on_grass_with_hero(res["closedImage"], doors)
        prev_name = f"t{idx+1:02d}_{b['id']}.png"
        scene.save(prev_dir / prev_name)
        b_out["preview"] = f"previews/{prev_name}"
        compiled_entries.append(b_out)
        qa_thumbs.append((f"{idx+1:02d}. {b['name']}", f"{b['width']}x{b['height']} · {tier} · {b['cat']}", scene))

        if idx == featured_gif_index and doors:
            # Render 2x animated door GIF for featured building
            seq = [0, 0, 1, 2, 3, 3, 3, 2, 1, 0]
            durs = [550, 220, 110, 110, 750, 260, 180, 110, 110, 380]
            frames = []
            for fi in seq:
                cim = res["cavityImage"].copy()
                for d in doors:
                    stp = lib.load_door_strip(d["doorStrip"])
                    fw = int(d["w"]) * 16
                    cim.alpha_composite(stp.crop((fi * fw, 0, (fi + 1) * fw, 32)), (int(d["x"]) * 16, int(d["y"]) * 16))
                sc = render_on_grass_with_hero(cim, doors)
                frames.append(sc.resize((sc.width * 2, sc.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
            frames[0].save(out_dir / "anim_featured.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=False)

    # Build 2x5 visual QA contact sheet (with Korean CJK TrueType font if installed so zero tofu boxes!)
    from PIL import ImageFont
    font_ko = None
    font_sub = None
    for fp in (
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/NanumSquareRoundB.ttf",
        "/home/main/.local/share/fonts/D2Coding-Ver1.3.2-20180524-ligature.ttf",
    ):
        if Path(fp).is_file():
            font_ko = ImageFont.truetype(fp, 13)
            font_sub = ImageFont.truetype(fp, 11)
            break

    cw, ch = 360, 260
    rows_n = (len(qa_thumbs) + 1) // 2
    sheet = Image.new("RGBA", (2 * cw, rows_n * ch + 28), (22, 26, 34, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((10, 7), f"{pack_slug} — {pack_title} ({len(buildings)} Types, {atlas.total_tiles} Unique 2-Layer Tiles, pv=0, overlap=0)", fill=(235, 240, 250, 255), font=font_ko)
    for i, (title, sub, im) in enumerate(qa_thumbs):
        cx, cy = (i % 2) * cw, 28 + (i // 2) * ch
        scale = 2 if (im.width * 2 <= cw - 16 and im.height * 2 <= ch - 42) else 1
        sc = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sheet.alpha_composite(sc, (cx + (cw - sc.width) // 2, cy + 34 + (ch - 38 - sc.height) // 2))
        dr.rectangle([cx + 2, cy + 2, cx + cw - 3, cy + ch - 3], outline=(62, 72, 92, 255))
        dr.text((cx + 8, cy + 5), title, fill=(235, 240, 250, 255), font=font_ko)
        dr.text((cx + 8, cy + 21), sub, fill=(155, 175, 205, 255), font=font_sub)
    sheet.save(out_dir / "qa_10types.png")

    local_parts = sorted((out_dir / "parts").glob("*.png")) if (out_dir / "parts").is_dir() else []
    pack_doc = {
        "schema": "oprn-modular-catalog100-pack/1",
        "packSlug": pack_slug,
        "title": pack_title,
        "newPartsCount": len(local_parts),
        "typesCount": len(compiled_entries),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": 0,
        "overlapErrors": 0,
        "buildings": compiled_entries,
    }
    (out_dir / "pack_spec.json").write_text(json.dumps(pack_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return pack_doc
