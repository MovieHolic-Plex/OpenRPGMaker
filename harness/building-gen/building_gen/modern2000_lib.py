"""Shared 2-Layer Modular Global Modern 2,000-Building Library (`modern_city`).

Used by all 10 regional shared-part builders (`scripts/content/modern-bgen-v2/shared_<region>.py`),
all 100 building pack builders (`scripts/content/modern-bgen-v2/packs/m001..m100_*.py`),
and the unified bundler (`bake_modern2000.py`).

Guarantees across all 2,000 global modern buildings:
- Locked `fable-city.json` palette (42 ramps, 260 colors): pv=0, av=0, #000000=0px.
- True 2-layer RPG Maker cell compilation (lower=intact base, upper=transparent overlays,
  0px diff vs flat) + entrance/access metadata matching `src/project/kitTier.ts`.
- Built-in 8-connected grounding gate (zero floating rooftop/chimney/sign islands).
- Built-in opening non-overlap gate & flush bottom-row entrance validation.
- Rich Korean + English + region (`country:<region>`) tags for assistant discovery.
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from .assemble import _expand_macro
from .combinator import LayeredTileAtlas, OVERLAY_ONLY_ROLES
from .palette import TILE_SIZE

REPO = Path(__file__).resolve().parents[3]
MODERN_BGEN_ROOT = REPO / "tiledata/modern-city/bgen-v1"
GLOBAL2000_ROOT = REPO / "tiledata/modern-city/global2000"
SHARED_PARTS_ROOT = GLOBAL2000_ROOT / "shared_parts"
PACKS_ROOT = GLOBAL2000_ROOT / "packs"
PAL_PATH = REPO / "harness/building-gen/palettes/fable-city.json"

REGIONS: tuple[str, ...] = (
    "jp", "kr", "cn", "us", "eu", "sea", "kp", "af", "latam", "global",
)

REGION_META: dict[str, dict[str, Any]] = {
    "jp": {"ko": "일본", "en": "Japan", "tags": ["country:jp", "region:jp", "일본", "도쿄", "japan", "tokyo", "japanese"]},
    "kr": {"ko": "한국", "en": "Korea", "tags": ["country:kr", "region:kr", "한국", "서울", "korea", "seoul", "korean"]},
    "cn": {"ko": "중국", "en": "China", "tags": ["country:cn", "region:cn", "중국", "상하이", "베이징", "china", "chinese"]},
    "us": {"ko": "미국", "en": "USA", "tags": ["country:us", "country:west", "region:us", "미국", "뉴욕", "usa", "american"]},
    "eu": {"ko": "유럽", "en": "Europe", "tags": ["country:eu", "country:west", "region:eu", "유럽", "europe", "european"]},
    "sea": {"ko": "동남아", "en": "Southeast Asia", "tags": ["country:sea", "region:sea", "동남아", "southeast-asia", "tropical"]},
    "kp": {"ko": "북한", "en": "North Korea", "tags": ["country:kp", "region:kp", "북한", "평양", "north-korea", "pyongyang"]},
    "af": {"ko": "아프리카", "en": "Africa", "tags": ["country:af", "region:af", "아프리카", "africa", "african"]},
    "latam": {"ko": "남미", "en": "Latin America", "tags": ["country:latam", "region:latam", "남미", "중남미", "latin-america"]},
    "global": {"ko": "중동·글로벌", "en": "MENA & Global", "tags": ["country:global", "region:global", "중동", "글로벌", "현대", "mena", "global", "modern"]},
}

_PAL_DOC = json.loads(PAL_PATH.read_text(encoding="utf-8"))
RAMPS_HEX: dict[str, tuple[str, ...]] = {
    name: tuple(cols) for name, cols in _PAL_DOC["ramps"].items()
}
RAMPS_RGBA: dict[str, tuple[tuple[int, int, int, int], ...]] = {}
ALLOWED_RGB: set[tuple[int, int, int]] = set()
for _rname, _cols in RAMPS_HEX.items():
    rgba_list = []
    for _hx in _cols:
        _h = _hx.lstrip("#")
        _rgb = (int(_h[0:2], 16), int(_h[2:4], 16), int(_h[4:6], 16))
        ALLOWED_RGB.add(_rgb)
        rgba_list.append((*_rgb, 255))
    RAMPS_RGBA[_rname] = tuple(rgba_list)

TRANSPARENT: tuple[int, int, int, int] = (0, 0, 0, 0)


def ramp(name: str) -> tuple[tuple[int, int, int, int], ...]:
    """Return RGBA tuple for a locked fable-city.json ramp (darkest -> brightest)."""
    if name not in RAMPS_RGBA:
        raise KeyError(f"Unknown ramp '{name}'. Available: {sorted(RAMPS_RGBA)}")
    return RAMPS_RGBA[name]


def rc(name: str, idx: int) -> tuple[int, int, int, int]:
    """Return a single RGBA color from a locked fable-city.json ramp (clamped)."""
    r = ramp(name)
    if idx < 0:
        idx = max(0, len(r) + idx)
    return r[min(max(0, idx), len(r) - 1)]


def pal_color(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ALLOWED_RGB, f"Color {hx} not in locked fable-city.json palette!"
    return (*t, 255)


def verify_modern_part(im: Image.Image, label: str = "part", *, max_dark0_ratio: float = 0.32) -> dict[str, Any]:
    """Validate 16px grid, binary alpha, zero #000000, pv=0 against fable-city.json."""
    arr = np.asarray(im.convert("RGBA"))
    h, w, _ = arr.shape
    assert h > 0 and w > 0 and h % 16 == 0 and w % 16 == 0, f"{label}: size {w}x{h} not positive multiple of 16"
    alphas = set(np.unique(arr[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{label}: semi-transparent alpha {alphas}"
    mask = arr[:, :, 3] == 255
    opaque_px = int(mask.sum())
    if opaque_px > 0:
        uniq = set(map(tuple, arr[mask, :3].tolist()))
        assert (0, 0, 0) not in uniq, f"{label}: pure #000000 forbidden"
        bad = uniq - ALLOWED_RGB
        assert not bad, f"{label}: palette violations {list(bad)[:5]}"
        darkest = (arr[mask, 0].astype(int) + arr[mask, 1].astype(int) + arr[mask, 2].astype(int)) < 68
        dark0_ratio = float(darkest.mean())
    else:
        dark0_ratio = 0.0
    return {"w": w // 16, "h": h // 16, "opaquePx": opaque_px, "dark0Ratio": round(dark0_ratio, 4)}


def save_modern_part(im: Image.Image, out_path: Path, *, check_dark0: bool = False) -> Path:
    info = verify_modern_part(im, out_path.name)
    if check_dark0:
        assert info["dark0Ratio"] <= 0.32, f"{out_path.name}: dark0Ratio={info['dark0Ratio']} > 0.32"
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


def check_grounded_8conn(im: Image.Image, bid: str, *, min_floating_px: int = 8) -> None:
    """Forbid detached floating pixel islands (e.g., floating rooftop chimneys/antennas/signs).

    Uses 8-connected components on opaque pixels. Any component >= `min_floating_px` that is
    completely disconnected from the main grounded building body raises ValueError.
    """
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=np.bool_)
    comps: list[tuple[int, int, int, int, int]] = []  # (size, min_y, max_y, min_x, max_x)

    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or visited[sy, sx]:
                continue
            q = deque([(sy, sx)])
            visited[sy, sx] = True
            sz = 0
            my0 = my1 = sy
            mx0 = mx1 = sx
            while q:
                y, x = q.popleft()
                sz += 1
                if y < my0: my0 = y
                if y > my1: my1 = y
                if x < mx0: mx0 = x
                if x > mx1: mx1 = x
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
            comps.append((sz, my0, my1, mx0, mx1))

    assert comps, f"{bid}: completely empty building sprite"
    comps.sort(key=lambda c: c[0], reverse=True)
    main_sz, main_y0, main_y1, _, _ = comps[0]
    assert main_y1 >= h - 16, f"{bid}: main body not grounded near bottom row (max_y={main_y1}, h={h})"
    for sz, y0, y1, x0, x1 in comps[1:]:
        # Allow tiny intentional ground-row curb/planter/sign accents touching bottom row (y1 >= h - 16)
        if sz >= min_floating_px and y1 < h - 16:
            raise ValueError(
                f"{bid}: floating disconnected component ({sz}px at x={x0}..{x1}, y={y0}..{y1}) — must be grounded onto roof/wall!"
            )


class ModernPartLibrary:
    """Loads verified 16px modern modular parts from bgen-v1, shared_parts/<region>, and pack dirs."""

    def __init__(
        self,
        regions: tuple[str, ...] | list[str] | None = None,
        extra_part_dirs: list[Path] | None = None,
        *,
        load_all_packs: bool = False,
    ) -> None:
        self.part_paths: dict[str, Path] = {}
        self.part_images: dict[str, Image.Image] = {}
        self.part_roles: dict[str, str] = {}
        self.part_cells: dict[str, list[list[tuple[Image.Image, bool] | None]]] = {}

        search_dirs: list[Path] = []
        v1_parts = MODERN_BGEN_ROOT / "parts"
        if v1_parts.is_dir():
            search_dirs.append(v1_parts)

        reg_list = list(regions) if regions is not None else list(REGIONS)
        # Load global shared first, then requested regional shared dirs
        if "global" in reg_list:
            gdir = SHARED_PARTS_ROOT / "global"
            if gdir.is_dir():
                search_dirs.append(gdir)
        for r in reg_list:
            if r == "global":
                continue
            rdir = SHARED_PARTS_ROOT / r
            if rdir.is_dir():
                search_dirs.append(rdir)

        if load_all_packs and PACKS_ROOT.is_dir():
            for sub in sorted(PACKS_ROOT.iterdir()):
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
                    continue
                self.register_file(pid, fp)

    def _infer_role(self, pid: str) -> str:
        lo = pid.lower()
        if any(k in lo for k in ("_deck_", "_roof_", "_wall_", "_base_", "_plinth_", "_parapet_", "_gable_", "_porch_", "_terrace_", "_col_", "_arcade_")):
            if not any(k in lo for k in ("_win_", "_door_", "_sign_", "_awning_", "_balc_", "_ac_", "_hvac_", "_tank_", "_antenna_", "_solar_", "_chimney_", "_crown_", "_spire_", "_prop_", "_addon_")):
                return "structural"
        if "_ao_" in lo or "shadow" in lo:
            return "ao_shadow"
        if any(k in lo for k in ("_door_", "door_", "_cavity", "cavity_", "_entry_", "_portal_", "_shutter_", "_gate_")):
            return "door_cavity"
        if any(k in lo for k in ("_win_", "win_", "_window_", "_glass_bay", "_storefront_win")):
            return "window"
        if any(k in lo for k in ("_sign_", "_neon_", "_awning_", "_balc_", "_ac_", "_hvac_", "_tank_", "_antenna_", "_dish_", "_solar_", "_ladder_", "_fire_escape", "_pipe_", "_banner_", "_lantern_", "_prop_", "_addon_", "_plant_", "_flower_")):
            return "prop_addon"
        if "chimney" in lo or "_vent_" in lo:
            return "chimney_topdown"
        if any(k in lo for k in ("_crown_", "_dome_", "_spire_", "_cupola_", "_penthouse_", "_pagoda_cap")):
            return "crown"
        if "skybridge" in lo:
            return "skybridge"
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

    def compile_building(
        self,
        spec: dict[str, Any],
        atlas: LayeredTileAtlas,
        *,
        render_images: bool = True,
        check_grounding: bool = True,
    ) -> dict[str, Any]:
        """Compile a building recipe dict into 2-layer rows + rendered image + strict gates."""
        tw, th = int(spec["width"]), int(spec["height"])
        bid = str(spec["id"])
        assert 4 <= tw <= 18 and 4 <= th <= 15, f"{bid}: size {tw}x{th} outside modern 4..18 x 4..15"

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

        # Validate entrance(s) flush on bottom row
        door_events = list(spec.get("doorEvents") or [])
        assert door_events, f"{bid}: must have at least 1 entrance in doorEvents"
        for dev in door_events:
            dx, dy = int(dev["x"]), int(dev["y"])
            dw, dh = int(dev.get("w", 1)), int(dev.get("h", 1))
            assert 0 <= dx and dx + dw <= tw, f"{bid}: entrance x={dx}..{dx+dw} out of width {tw}"
            assert dy + dh == th, f"{bid}: entrance bottom y={dy+dh} must be flush with height {th}"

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
        pdiff = 0
        if render_images:
            cavity_im = lo_im.copy()
            cavity_im.alpha_composite(up_im)
            diff = np.abs(np.asarray(cavity_im, dtype=np.int16) - np.asarray(fl_im, dtype=np.int16))
            pdiff = int((diff.sum(axis=2) > 0).sum())
            assert pdiff == 0, f"{bid}: 2-layer pixel diff vs flat = {pdiff}"
            verify_modern_part(cavity_im, bid)
            if check_grounding:
                check_grounded_8conn(cavity_im, bid)

        return {
            "rows": rows,
            "dualCells": dual_cells,
            "pixelDiff": pdiff,
            "image": cavity_im,
        }


def make_pavement_tile() -> Image.Image:
    """16x16 neutral sidewalk tile using fable-city pavement ramp for contact sheets."""
    im = Image.new("RGBA", (16, 16), rc("pavement", 4))
    px = im.load()
    c_hi, c_mid, c_lo = rc("pavement", 5), rc("pavement", 4), rc("pavement", 3)
    for y in range(16):
        for x in range(16):
            if y == 0 or x == 0:
                px[x, y] = c_hi
            elif y == 15 or x == 15:
                px[x, y] = c_lo
            elif (x + y) % 7 == 0:
                px[x, y] = c_lo
            else:
                px[x, y] = c_mid
    return im


def render_pack_sheet(
    items: list[tuple[str, str, Image.Image]],
    out_path: Path,
    *,
    cols: int = 5,
    scale: int = 2,
) -> Path:
    """Render a crisp 2x contact sheet of all buildings in a pack on sidewalk tiles."""
    pave = make_pavement_tile()
    pad = 12
    lbl_h = 20
    max_w = max(im.width for _, _, im in items) * scale
    max_h = max(im.height for _, _, im in items) * scale
    cell_w = max_w + pad * 2
    cell_h = max_h + pad * 2 + lbl_h
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), rc("asphalt", 1))
    draw = ImageDraw.Draw(sheet)

    for idx, (bid, label, im) in enumerate(items):
        r, c = divmod(idx, cols)
        ox = 8 + c * cell_w
        oy = 8 + r * cell_h
        # Sidewalk backdrop inside card
        card = Image.new("RGBA", (cell_w - 8, cell_h - lbl_h - 4), rc("pavement", 4))
        for ty in range(0, card.height, 16):
            for tx in range(0, card.width, 16):
                card.paste(pave, (tx, ty))
        scaled = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        px = (card.width - scaled.width) // 2
        py = card.height - scaled.height - 6
        card.alpha_composite(scaled, (px, max(4, py)))
        sheet.paste(card, (ox + 4, oy + 4))
        draw.text((ox + 6, oy + cell_h - lbl_h + 2), f"{bid} ({im.width//16}x{im.height//16})", fill=rc("white", 6))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return out_path


def build_modern_pack(
    pack_id: str,
    pack_code: str,
    region: str,
    title: str,
    buildings: list[dict[str, Any]],
    *,
    extra_part_dirs: list[Path] | None = None,
    render_sheet: bool = True,
) -> dict[str, Any]:
    """Compile, verify, and persist a 20-building global modern pack."""
    assert region in REGIONS, f"Invalid region '{region}'"
    assert len(buildings) == 20, f"{pack_id}: expected 20 buildings, got {len(buildings)}"

    pack_dir = PACKS_ROOT / pack_id
    out_img_dir = pack_dir / "assembled"
    out_img_dir.mkdir(parents=True, exist_ok=True)

    lib = ModernPartLibrary(
        regions=[region, "global"],
        extra_part_dirs=[pack_dir / "parts", *(extra_part_dirs or [])],
    )
    atlas = LayeredTileAtlas()
    sheet_items: list[tuple[str, str, Image.Image]] = []
    manifest_entries: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for b in buildings:
        bid = str(b["id"])
        assert bid not in seen_ids, f"{pack_id}: duplicate building id '{bid}'"
        seen_ids.add(bid)

        compiled = lib.compile_building(b, atlas, render_images=True, check_grounding=True)
        im: Image.Image = compiled["image"]
        out_png = out_img_dir / f"{bid}.png"
        im.save(out_png)
        sheet_items.append((bid, str(b.get("nameKo") or bid), im))

        tw, th = int(b["width"]), int(b["height"])
        door_events = list(b["doorEvents"])
        tier = compute_kit_tier(tw, th, len(door_events))
        rmeta = REGION_META[region]
        tags = list(dict.fromkeys([
            "mc", "building-gen", "global-modern-2000", "layered-2l", "building",
            f"tier:{tier}", tier, f"cat:{b.get('category', 'commercial')}",
            f"pack:{pack_id}",
            *rmeta["tags"],
            *(b.get("tags") or []),
        ]))
        manifest_entries.append({
            "id": bid,
            "packId": pack_id,
            "packCode": pack_code,
            "region": region,
            "nameKo": b["nameKo"],
            "nameEn": b.get("nameEn") or bid,
            "category": b.get("category", "commercial"),
            "style": b.get("style", region),
            "interior": b.get("interior", "shop"),
            "width": tw,
            "height": th,
            "tier": tier,
            "doorEvents": door_events,
            "tags": tags,
            "stamps": b["stamps"],
            "dualCells": compiled["dualCells"],
            "pixelDiff": compiled["pixelDiff"],
            "assembledPng": str(out_png.relative_to(REPO)),
        })

    if render_sheet:
        render_pack_sheet(sheet_items, pack_dir / "contact_sheet.png", cols=5, scale=2)

    manifest = {
        "packId": pack_id,
        "packCode": pack_code,
        "region": region,
        "title": title,
        "count": len(manifest_entries),
        "uniqueTilesInPack": len(atlas.tiles),
        "buildings": manifest_entries,
    }
    (pack_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[{pack_id}] OK: {len(manifest_entries)} buildings, {len(atlas.tiles)} unique tiles in pack, 0 errors")
    return manifest
