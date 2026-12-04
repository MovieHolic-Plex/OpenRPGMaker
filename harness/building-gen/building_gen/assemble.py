"""Deterministic 16px-Grid Modular Building Assembler & Compound Gate Validator (C1-C8)."""
from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .gates import CANONICAL_TOPOLOGIES, verify_parts_collection
from .palette import TILE_SIZE, load_palette, luminance_map, pixel_sha256


@dataclasses.dataclass
class AssembledCompound:
    id: str
    name: str
    topology: str
    tier: str
    width: int
    height: int
    image: Image.Image
    walk_grid: list[list[str]]  # '.' empty, 'B' passable ground/stair, 'O' overhead passable, 'S' solid, 'D' door
    door: dict[str, int]
    access: list[dict[str, int]]
    sign_slot: dict[str, int] | None
    labels: dict[str, str] | None
    tags: list[str]
    description: str
    open_cell_ratio: float
    pixel_sha256: str


def _expand_macro(macro: dict[str, Any]) -> list[dict[str, Any]]:
    """Expand high-level span macros (`ridge_span`, `wall_span`, `band_span`, `gable_wing`) into part stamps."""
    kind = macro.get("macro")
    if not kind:
        return [macro]
    x0, y0 = int(macro["x"]), int(macro["y"])
    out: list[dict[str, Any]] = []

    if kind == "ridge_span":
        w = int(macro["w"])
        left_p, mids, right_p = macro["left"], macro["mids"], macro["right"]
        lw = int(macro.get("leftW", 2))
        rw = int(macro.get("rightW", 2))
        out.append({"part": left_p, "x": x0, "y": y0})
        for idx, cx in enumerate(range(x0 + lw, x0 + w - rw)):
            out.append({"part": mids[idx % len(mids)], "x": cx, "y": y0})
        out.append({"part": right_p, "x": x0 + w - rw, "y": y0})
        return out

    if kind in ("wall_span", "band_span"):
        w = int(macro["w"])
        left_p, mids, right_p = macro["left"], macro["mids"], macro["right"]
        out.append({"part": left_p, "x": x0, "y": y0})
        for idx, cx in enumerate(range(x0 + 1, x0 + w - 1)):
            out.append({"part": mids[idx % len(mids)], "x": cx, "y": y0})
        out.append({"part": right_p, "x": x0 + w - 1, "y": y0})
        return out

    if kind == "gable_wing":
        # Valley (`4x2`) -> Slope (`4x1` * depth_rows) -> Front Gable (`4x2`)
        cy = y0
        if "valley" in macro:
            out.append({"part": macro["valley"], "x": x0, "y": cy})
            cy += int(macro.get("valleyH", 2))
        slope_p = macro.get("slope")
        for _ in range(int(macro.get("slopeRows", 1))):
            if slope_p:
                out.append({"part": slope_p, "x": x0, "y": cy})
                cy += int(macro.get("slopeH", 1))
        out.append({"part": macro["front"], "x": x0, "y": cy})
        return out

    if kind == "deck_9slice":
        # Arbitrary w x h 3/4 flat/mansard roof deck 9-slice
        w, h = int(macro["w"]), int(macro["h"])
        n_list = macro["n"] if isinstance(macro["n"], list) else [macro["n"]]
        s_list = macro["s"] if isinstance(macro["s"], list) else [macro["s"]]
        w_list = macro["w_edge"] if isinstance(macro["w_edge"], list) else [macro["w_edge"]]
        e_list = macro["e_edge"] if isinstance(macro["e_edge"], list) else [macro["e_edge"]]
        c_list = macro["center"] if isinstance(macro["center"], list) else [macro["center"]]
        for dy in range(h):
            for dx in range(w):
                gx, gy = x0 + dx, y0 + dy
                if dy == 0 and dx == 0:
                    p = macro["nw"]
                elif dy == 0 and dx == w - 1:
                    p = macro["ne"]
                elif dy == h - 1 and dx == 0:
                    p = macro["sw"]
                elif dy == h - 1 and dx == w - 1:
                    p = macro["se"]
                elif dy == 0:
                    p = n_list[(dx - 1) % len(n_list)]
                elif dy == h - 1:
                    p = s_list[(dx - 1) % len(s_list)]
                elif dx == 0:
                    p = w_list[(dy - 1) % len(w_list)]
                elif dx == w - 1:
                    p = e_list[(dy - 1) % len(e_list)]
                else:
                    p = c_list[(dx + dy) % len(c_list)]
                out.append({"part": p, "x": gx, "y": gy})
        return out

    if kind == "porch_span":
        # Walkable 3/4 porch deck span + optional front posts + projecting stair
        w = int(macro["w"])
        left_p, mids, right_p = macro["left"], macro["mids"], macro["right"]
        out.append({"part": left_p, "x": x0, "y": y0})
        for idx, cx in enumerate(range(x0 + 1, x0 + w - 1)):
            out.append({"part": mids[idx % len(mids)], "x": cx, "y": y0})
        out.append({"part": right_p, "x": x0 + w - 1, "y": y0})
        if macro.get("stairPart") is not None:
            out.append({
                "part": macro["stairPart"],
                "x": x0 + int(macro.get("stairDx", w // 2 - 1)),
                "y": y0 + int(macro.get("stairDy", 1)),
            })
        if macro.get("postPart") and macro.get("posts"):
            post_y = y0 + int(macro.get("postDy", -1))
            for pdx in macro["posts"]:
                out.append({"part": macro["postPart"], "x": x0 + int(pdx), "y": post_y})
        return out

    raise ValueError(f"Unknown stamp macro: {kind}")


def assemble_compound(
    comp_spec: dict[str, Any],
    part_defs: dict[str, dict[str, Any]],
    part_images: dict[str, Image.Image],
) -> tuple[AssembledCompound, list[str]]:
    cid = str(comp_spec["id"])
    name = str(comp_spec.get("name", cid))
    topology = str(comp_spec.get("topology", "courtyard_u"))
    tier = str(comp_spec.get("tier", "xlarge"))
    tw, th = int(comp_spec["w"]), int(comp_spec["h"])
    errs: list[str] = []

    if topology not in CANONICAL_TOPOLOGIES:
        errs.append(f"{cid}: topology '{topology}' not in {sorted(CANONICAL_TOPOLOGIES)}")

    canvas = Image.new("RGBA", (tw * TILE_SIZE, th * TILE_SIZE), (0, 0, 0, 0))
    cell_role: list[list[str]] = [["." for _ in range(tw)] for _ in range(th)]

    raw_ops = comp_spec.get("stamps") or []
    expanded: list[dict[str, Any]] = []
    for op in raw_ops:
        expanded.extend(_expand_macro(op))

    accepted_stamps: list[dict[str, Any]] = []
    for st in expanded:
        pid = str(st["part"])
        sx, sy = int(st["x"]), int(st["y"])
        if pid not in part_images:
            errs.append(f"{cid}: unknown part '{pid}'")
            continue
        pim = part_images[pid]
        pdef = part_defs[pid]
        prole = str(pdef.get("role", "prop_addon"))
        pw, ph = pim.width // TILE_SIZE, pim.height // TILE_SIZE
        if sx < 0 or sy < 0 or sx + pw > tw or sy + ph > th:
            errs.append(f"{cid}: stamp {pid} at ({sx},{sy}) size {pw}x{ph} exceeds compound {tw}x{th}")
            continue
        canvas.alpha_composite(pim, (sx * TILE_SIZE, sy * TILE_SIZE))
        accepted_stamps.append(st)

        walk_override = st.get("walk")
        parr = np.asarray(pim)
        for dy in range(ph):
            for dx in range(pw):
                sub = parr[dy * TILE_SIZE : (dy + 1) * TILE_SIZE, dx * TILE_SIZE : (dx + 1) * TILE_SIZE, 3]
                if not sub.any():
                    continue
                gx, gy = sx + dx, sy + dy
                if walk_override in ("B", "O", "S"):
                    cell_role[gy][gx] = walk_override
                elif prole == "terrace_stair":
                    # Central stair run is passable 'B', flanking retaining walls are 'S'
                    c0 = pw // 4
                    c1 = pw - c0
                    cell_role[gy][gx] = "B" if c0 <= dx < c1 else "S"
                elif prole == "skybridge":
                    # Upper bridge rows are overhead 'O'; bottom piers on edges 'S', open center stays '.'/'B'
                    if dy < ph - 1:
                        cell_role[gy][gx] = "O"
                    else:
                        opaque_frac = float((sub == 255).mean())
                        cell_role[gy][gx] = "S" if opaque_frac > 0.35 else "B"
                elif prole == "piloti_bay":
                    if dy < ph - 1:
                        cell_role[gy][gx] = "S"
                    else:
                        opaque_frac = float((sub == 255).mean())
                        cell_role[gy][gx] = "S" if opaque_frac > 0.45 else "B"
                elif prole in ("porch_left", "porch_mid", "porch_right"):
                    cell_role[gy][gx] = "B"
                elif prole == "porch_column":
                    # Foreground structural column spanning wall + porch deck:
                    # keep underlying wall ('S'), mark upper porch span overhead ('O'), anchor foot at deck front ('S')
                    if dy == ph - 1:
                        cell_role[gy][gx] = "S"
                    elif cell_role[gy][gx] == "B":
                        cell_role[gy][gx] = "O"
                elif prole in ("roof_left", "roof_mid", "roof_right", "crown", "tower_top", "deck_corner", "deck_edge", "deck_fill") and dy == 0 and not (sub == 255).all():
                    cell_role[gy][gx] = "O"
                else:
                    cell_role[gy][gx] = "S"

    # Explicit passable overrides (e.g. open courtyard / breezeway alleys / terrace steps)
    for cell_xy in comp_spec.get("passableCells") or []:
        gx, gy = int(cell_xy[0]), int(cell_xy[1])
        if 0 <= gx < tw and 0 <= gy < th:
            arr_cell = np.asarray(canvas.crop((gx * TILE_SIZE, gy * TILE_SIZE, (gx + 1) * TILE_SIZE, (gy + 1) * TILE_SIZE)))
            cell_role[gy][gx] = "O" if arr_cell[:, :, 3].any() and gy < th - 1 else "B"

    door_cfg = comp_spec.get("door")
    if not isinstance(door_cfg, dict):
        errs.append(f"{cid}: missing explicit 'door' dict")
        door = {"dx": tw // 2 - 1, "dy": th - 1, "w": 2, "h": 1}
    else:
        door = {
            "dx": int(door_cfg["dx"]),
            "dy": int(door_cfg["dy"]),
            "w": int(door_cfg.get("w", 2)),
            "h": int(door_cfg.get("h", 1)),
        }

    for k in range(door["w"]):
        dx = door["dx"] + k
        dy = door["dy"]
        if 0 <= dx < tw and 0 <= dy < th:
            cell_role[dy][dx] = "D"
            # Mark any approach cells south of elevated door as walkable 'B'
            for sy_step in range(dy + 1, th):
                if cell_role[sy_step][dx] == "S":
                    cell_role[sy_step][dx] = "B"

    access_y = th if door["dy"] >= th - 1 else door["dy"] + 1
    access = [{"dx": door["dx"] + k, "dy": access_y} for k in range(door["w"])]

    # C1: Tier area agreement with src/project/kitTier.ts
    area = tw * th
    expected_tier = "xlarge" if area >= 150 else ("large" if area >= 72 else ("medium" if area >= 40 else "small"))
    if tier != expected_tier:
        errs.append(f"{cid}: declared tier='{tier}' disagrees with {tw}x{th}={area} ({expected_tier})")

    # C2: Non-boxy massing check (building-kit A8 + stepped ground/courtyard/breezeway check)
    arr_full = np.asarray(canvas)
    open_or_walk_cells = 0
    col_top: list[int] = []
    col_bot: list[int] = []
    breezeway_cells = 0
    for gx in range(tw):
        first_y = None
        last_y = None
        for gy in range(th):
            sub_a = arr_full[gy * TILE_SIZE : (gy + 1) * TILE_SIZE, gx * TILE_SIZE : (gx + 1) * TILE_SIZE, 3]
            has_px = bool(sub_a.any())
            if not has_px or cell_role[gy][gx] in (".", "B"):
                open_or_walk_cells += 1
            if cell_role[gy][gx] == "B":
                breezeway_cells += 1
            if has_px:
                if first_y is None:
                    first_y = gy
                last_y = gy
        if first_y is not None and last_y is not None:
            col_top.append(first_y)
            col_bot.append(last_y)

    open_ratio = open_or_walk_cells / max(1, area)
    skyline_step = (max(col_top) - min(col_top)) if col_top else 0
    ground_step = (max(col_bot) - min(col_bot)) if col_bot else 0
    if open_ratio < 0.06 or (skyline_step < 1 and ground_step < 1 and breezeway_cells < 2):
        errs.append(
            f"{cid}: boxy monolith rejected (open_ratio={open_ratio:.2f}, skyline_step={skyline_step}, ground_step={ground_step}, breezeway={breezeway_cells})"
        )

    # C3: Door must contain opaque pixels and unobstructed south access
    for k in range(door["w"]):
        dx, dy = door["dx"] + k, door["dy"]
        if not (0 <= dx < tw and 0 <= dy < th):
            errs.append(f"{cid}: door cell ({dx},{dy}) out of bounds")
        else:
            sub_a = arr_full[dy * TILE_SIZE : (dy + 1) * TILE_SIZE, dx * TILE_SIZE : (dx + 1) * TILE_SIZE, 3]
            if not sub_a.any():
                errs.append(f"{cid}: door cell ({dx},{dy}) is completely transparent")

    # C5: Load-bearing column continuity — every `porch_column` must connect directly to an
    #     overhead roof/beam (`gy_top - 1` opaque) and rest on a solid deck/plinth (`gy_bot + 1` opaque)
    for st in accepted_stamps:
        pid = str(st["part"])
        pdef = part_defs.get(pid)
        pim = part_images.get(pid)
        if not pdef or not pim or pdef.get("role") != "porch_column":
            continue
        sx, sy = int(st["x"]), int(st["y"])
        parr_a = np.asarray(pim)[:, :, 3]
        best_x, best_y0, best_y1, best_len = -1, 0, 0, 0
        for lx in range(pim.width):
            ys = np.where(parr_a[:, lx] == 255)[0]
            if ys.size > best_len and int(ys[-1] - ys[0] + 1) == int(ys.size):
                best_len = int(ys.size)
                best_x, best_y0, best_y1 = lx, int(ys[0]), int(ys[-1])
        if best_x >= 0:
            gx_px = sx * TILE_SIZE + best_x
            gy_top = sy * TILE_SIZE + best_y0
            gy_bot = sy * TILE_SIZE + best_y1
            if gy_top <= 0 or arr_full[gy_top - 1, gx_px, 3] != 255:
                errs.append(
                    f"{cid}: porch_column '{pid}' at ({sx},{sy}) is headless — no overhead roof/beam touching top pixel ({gx_px},{gy_top - 1})"
                )
            if gy_bot + 1 >= arr_full.shape[0] or arr_full[gy_bot + 1, gx_px, 3] != 255:
                errs.append(
                    f"{cid}: porch_column '{pid}' at ({sx},{sy}) floats in air — no porch/plinth surface beneath foot ({gx_px},{gy_bot + 1})"
                )

    # C6: Stair Overbite & Threshold Continuity — when an approach stair is stamped below `door.dy`,
    #     forbid dark under-porch cavities or P8 contact-shadow trenches severing the stair from the landing!
    if door["dy"] < th - 1:
        sx0 = max(0, door["dx"] * TILE_SIZE)
        sx1 = min(arr_full.shape[1], (door["dx"] + door["w"]) * TILE_SIZE)
        y_seam = (door["dy"] + 1) * TILE_SIZE
        stair_tile_a = arr_full[y_seam : min(arr_full.shape[0], y_seam + TILE_SIZE), sx0:sx1, 3]
        if stair_tile_a.size > 0 and float((stair_tile_a == 255).mean()) >= 0.45:
            lum_full = luminance_map(arr_full)
            for y_cut in range(max(4, y_seam - 4), min(arr_full.shape[0] - 5, y_seam + 2)):
                band_a = arr_full[y_cut : y_cut + 2, sx0:sx1, 3] == 255
                up_a = arr_full[y_cut - 4 : y_cut - 1, sx0:sx1, 3] == 255
                dn_a = arr_full[y_cut + 2 : y_cut + 5, sx0:sx1, 3] == 255
                if float(band_a.mean()) >= 0.80 and int(up_a.sum()) >= 16 and int(dn_a.sum()) >= 16:
                    band_l = float(lum_full[y_cut : y_cut + 2, sx0:sx1][band_a].mean())
                    up_l = float(lum_full[y_cut - 4 : y_cut - 1, sx0:sx1][up_a].mean())
                    dn_l = float(lum_full[y_cut + 2 : y_cut + 5, sx0:sx1][dn_a].mean())
                    if band_l < 24.0 and up_l > 62.0 and dn_l > 62.0:
                        errs.append(
                            f"{cid}: stair threshold continuity C6 failed — dark shadow trench (L={band_l:.1f} between {up_l:.1f} and {dn_l:.1f}) "
                            f"severs stair at y={y_cut}px; use Stair Overbite (`stairDy=1` 2-tile stair or unshadowed threshold landing)"
                        )
                        break

    # C7: Under-Eave & Mid-Wall Vertical Seam Slit Gate — forbid hollow vertical grass slits
    #     (`>= 24px` tall) under an opaque roof eave when flanked within 3 tiles (`48px`) on
    #     both left and right by solid building walls/towers (exempting declared passable/open bays).
    H_px, W_px = arr_full.shape[:2]
    alpha_full = arr_full[:, :, 3] > 0
    open_arch_mask = np.zeros((H_px, W_px), dtype=bool)
    for ry in range(th):
        for rx in range(tw):
            if cell_role[ry][rx] in ("B", "O"):
                open_arch_mask[ry * TILE_SIZE : (ry + 1) * TILE_SIZE, rx * TILE_SIZE : (rx + 1) * TILE_SIZE] = True
    eave_cols_by_y: dict[int, set[int]] = {}
    for st in accepted_stamps:
        pid = str(st["part"])
        pdef = part_defs.get(pid)
        if not pdef:
            continue
        role = str(pdef.get("role", ""))
        sx, sy = int(st["x"]), int(st["y"])
        pw, ph = int(pdef.get("w", 1)), int(pdef.get("h", 1))
        if role in {"piloti_bay", "skybridge", "arcade_bay", "porch_column", "awning", "porch_left", "porch_mid", "porch_right"}:
            open_arch_mask[sy * TILE_SIZE : (sy + ph) * TILE_SIZE, sx * TILE_SIZE : (sx + pw) * TILE_SIZE] = True
        if role in {"roof_left", "roof_mid", "roof_right"}:
            y_eave = (sy + ph) * TILE_SIZE
            if 0 < y_eave < H_px:
                bucket = eave_cols_by_y.setdefault(y_eave, set())
                for xx in range(sx * TILE_SIZE, min(W_px, (sx + pw) * TILE_SIZE)):
                    if alpha_full[y_eave - 1, xx]:
                        bucket.add(xx)

    eave_pairs: list[tuple[int, int]] = []
    for y_eave, cols_set in sorted(eave_cols_by_y.items()):
        sorted_xs = sorted(cols_set)
        idx_x = 0
        while idx_x < len(sorted_xs):
            run_x0 = sorted_xs[idx_x]
            run_x1 = run_x0
            while idx_x + 1 < len(sorted_xs) and sorted_xs[idx_x + 1] == run_x1 + 1:
                idx_x += 1
                run_x1 = sorted_xs[idx_x]
            # Trim 2px only at exterior ends of the assembled contiguous eave span (preserving internal stamp seams!)
            for xx in range(run_x0 + 2, run_x1 - 1):
                eave_pairs.append((xx, y_eave))
            idx_x += 1

    slit_cols: list[tuple[int, int, int]] = []
    flank_px = 3 * TILE_SIZE
    for xx, y_eave in sorted(eave_pairs):
        y_end = min(H_px, y_eave + 3 * TILE_SIZE)
        if y_end - y_eave < 24:
            continue
        cur_run = 0
        best_run = 0
        lx0 = max(0, xx - flank_px)
        rx1 = min(W_px, xx + flank_px + 1)
        for yy in range(y_eave, y_end):
            is_flanked_empty = (
                (not alpha_full[yy, xx])
                and (not open_arch_mask[yy, xx])
                and bool(alpha_full[yy, lx0:xx].any())
                and bool(alpha_full[yy, xx + 1 : rx1].any())
            )
            if is_flanked_empty:
                cur_run += 1
                if cur_run > best_run:
                    best_run = cur_run
            else:
                cur_run = 0
        if best_run >= 24:
            slit_cols.append((xx, y_eave, best_run))
    if slit_cols:
        x_first, y_first, h_first = slit_cols[0]
        x_last = slit_cols[-1][0]
        errs.append(
            f"{cid}: vertical wall-seam slit C7 failed — {len(slit_cols)}px wide x {h_first}px tall hollow gap "
            f"(x={x_first}..{x_last}, y>={y_first}) directly under roof eave between flanking walls/towers; "
            f"extend `wall_mid`/`band_mid` behind overlapping tower/wing margins"
        )

    # C8: Foreground Terrace / Balustrade Contiguity Gate — forbid floating `wall_fence` stamps
    #     that leave `>= 7` consecutive horizontal transparent rows (`>= 75%` clear across width)
    #     between an upper building plinth (within 1 tile above the fence) and the balustrade rail.
    for st in accepted_stamps:
        pid = str(st["part"])
        pdef = part_defs.get(pid)
        if not pdef or pdef.get("role") != "wall_fence":
            continue
        sx, sy = int(st["x"]), int(st["y"])
        pw, ph = int(pdef.get("w", 1)), int(pdef.get("h", 1))
        if sy <= 0:
            continue
        x0, x1 = sx * TILE_SIZE, min(W_px, (sx + pw) * TILE_SIZE)
        y0, y1 = sy * TILE_SIZE, min(H_px, (sy + ph) * TILE_SIZE)
        if x1 <= x0 or y0 <= 0 or y1 <= y0:
            continue
        y_plinth = None
        for yp in range(y0 - 1, max(-1, y0 - TILE_SIZE - 1), -1):
            if float(alpha_full[yp, x0:x1].mean()) >= 0.75:
                y_plinth = yp
                break
        if y_plinth is not None:
            cur_gap = 0
            max_gap = 0
            for yy in range(y_plinth + 1, y1):
                if float((~alpha_full[yy, x0:x1]).mean()) >= 0.75 and bool(alpha_full[yy + 1 : y1, x0:x1].any()):
                    cur_gap += 1
                    if cur_gap > max_gap:
                        max_gap = cur_gap
                else:
                    cur_gap = 0
            if max_gap >= 7:
                errs.append(
                    f"{cid}: floating balustrade/fence C8 failed — '{pid}' at ({sx},{sy}) leaves {max_gap}px tall "
                    f"consecutive horizontal transparent gap below building plinth; pave terrace deck or align fence flush with wall"
                )

    sign_slot = comp_spec.get("signSlot")
    labels = comp_spec.get("labels")
    if sign_slot and labels:
        for loc in ("ko", "en", "ja", "zh"):
            if not labels.get(loc):
                errs.append(f"{cid}: missing '{loc}' in 4-locale signboard labels")

    tags = list(dict.fromkeys([
        "building-gen",
        "modular-compound",
        f"topology:{topology}",
        f"tier:{tier}",
        tier,
        "building",
        "landmark",
        *(comp_spec.get("tags") or []),
    ]))

    comp = AssembledCompound(
        id=cid,
        name=name,
        topology=topology,
        tier=tier,
        width=tw,
        height=th,
        image=canvas,
        walk_grid=cell_role,
        door=door,
        access=access,
        sign_slot=dict(sign_slot) if isinstance(sign_slot, dict) else None,
        labels=dict(labels) if isinstance(labels, dict) else None,
        tags=tags,
        description=str(comp_spec.get("description") or f"{name} ({topology}, {tw}x{th})"),
        open_cell_ratio=open_ratio,
        pixel_sha256=pixel_sha256(canvas),
    )
    return comp, errs


def load_and_assemble_kit(
    kit_spec_path: str | Path,
    *,
    palette_override: str | Path | None = None,
    write_assembled: bool = True,
) -> tuple[dict[str, Any], dict[str, Image.Image], list[AssembledCompound], list[str], list[str]]:
    kp = Path(kit_spec_path).resolve()
    base_dir = kp.parent
    spec = json.loads(kp.read_text(encoding="utf-8"))

    pal_ref = palette_override or spec.get("palette")
    if not pal_ref:
        pal_path = Path(__file__).resolve().parents[1] / "palettes" / "fable-city.json"
    else:
        p = Path(pal_ref)
        pal_path = p if p.is_absolute() else (base_dir / p).resolve()
    palette = load_palette(pal_path)

    parts_dir = base_dir / str(spec.get("partsDir", "parts"))
    parts_list = spec.get("parts") or []
    errors, warnings = verify_parts_collection(parts_list, parts_dir, palette)

    part_defs: dict[str, dict[str, Any]] = {}
    part_images: dict[str, Image.Image] = {}
    for pdef in parts_list:
        pid = str(pdef["id"])
        part_defs[pid] = pdef
        png = parts_dir / str(pdef.get("file") or f"{pid}.png")
        if png.is_file():
            part_images[pid] = Image.open(png).convert("RGBA")

    compounds: list[AssembledCompound] = []
    comp_specs = spec.get("compounds") or []
    out_asm_dir = base_dir / str(spec.get("assembledDir", "assembled"))
    if write_assembled and comp_specs:
        out_asm_dir.mkdir(parents=True, exist_ok=True)

    used_topologies: set[str] = set()
    for cspec in comp_specs:
        comp, cerrs = assemble_compound(cspec, part_defs, part_images)
        errors.extend(cerrs)
        compounds.append(comp)
        used_topologies.add(comp.topology)
        if write_assembled:
            comp.image.save(out_asm_dir / f"{comp.id}.png", format="PNG", optimize=True)

    # C4: Topology diversity rule — >=3 compounds must span >=3 distinct topologies
    if len(compounds) >= 3 and len(used_topologies) < 3:
        errors.append(
            f"topology diversity gate C4 failed: {len(compounds)} compounds only use {sorted(used_topologies)} (require >=3 distinct topologies)"
        )

    return spec, part_images, compounds, errors, warnings
