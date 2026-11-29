#!/usr/bin/env python3
"""murim_wuxia 참고문서 굽기 — AI-REFERENCE-CONTRACT 필수 항목(입력→전체 하위/상위 정답 배열→원본 해상도 완성 그림 + 정상/오류 나란한 그림)을
실제 구성기(src/project/murimWuxiaComposer.ts) 및 실내 방 짓기 도구(build_hand_interior_room) 출력에서 기계적으로 생성한다.

  python3 scripts/content/murim-wuxia/bake_mu.py && python3 scripts/content/murim-wuxia/bake_refs_mu.py
"""
from __future__ import annotations

import collections
import json
import math
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "content" / "jp-city"))
import bake_lib as BL  # noqa: E402

DATA = json.loads((ROOT / "src/assets/murimWuxiaTileset.json").read_text(encoding="utf-8"))
RSPEC = json.loads((ROOT / "src/assets/murimWuxiaRoomSpec.json").read_text(encoding="utf-8"))
SHEET = Image.open(ROOT / "public/assets/murim-wuxia/murim-wuxia-chipset.png").convert("RGBA")
TPR = DATA["tilesPerRow"]
N = DATA["count"]
IMG_DIR = ROOT / "public/assets/murim-wuxia-references"
IMG_DIR.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "src/assets/murimWuxiaReferences.json"
FONT = ImageFont.truetype("/usr/share/fonts/truetype/nanum/NanumSquareB.ttf", 11)
URL = lambda name: f"/assets/murim-wuxia-references/{name}"

HEAD = (
    f"tilesetId `murim_wuxia` · 그림 `public/assets/murim-wuxia/murim-wuxia-chipset.png`"
    f"(텍스처 `tex_murim_wuxia`, **{N}칸**, 16px 칸, 시트 {TPR * 16}×{math.ceil(N / TPR) * 16}px, 한 줄 **{TPR}칸**). "
    "계열 `oprn-murim` — 다른 칩셋(조선 `joseon_baram`, 전국·에도 `sengoku_edo`, 버들항)의 칸 번호와 섞지 않는다. "
    "팔레트는 잠긴 `fable-city.json` (Carbon Medium 1-pass), 시점은 3/4 탑뷰."
)

OUTDOOR_EXAMPLES = [
    ("sect-mountain", "sect_mountain", 54, 46, 1, "명문정파 본산 54×46"),
    ("scholar-quarter", "scholar_quarter", 52, 40, 1, "강남 운하 사합원 52×40"),
]
INDOOR_EXAMPLES = [
    ("mu-inn-1f", "강호 객잔 1층 (주류 홀·부엌)"),
    ("mu-sect-hall", "문파 대전·장경각 실내"),
]


def arr(a: object) -> str:
    return json.dumps(a, separators=(",", ":"))


def passable(t: int) -> bool:
    return t < 0 or bool(DATA["passability"][t]["up"])


def star(t: int) -> bool:
    return t >= 0 and passable(t) and DATA["priority"][t] == "upper"


def cell_ok(lo: int, up: int) -> bool:
    if up >= 0 and not star(up):
        return passable(up)
    return lo >= 0 and passable(lo)


def render_layers(W: int, H: int, layers: list[list[int]]) -> Image.Image:
    canvas = Image.new("RGBA", (W * 16, H * 16), (20, 18, 28, 255))
    tile_cache: dict[int, Image.Image] = {}
    for layer in layers:
        if not layer:
            continue
        for idx, tid in enumerate(layer):
            if tid < 0 or tid >= N:
                continue
            if tid not in tile_cache:
                tx, ty = (tid % TPR) * 16, (tid // TPR) * 16
                tile_cache[tid] = SHEET.crop((tx, ty, tx + 16, ty + 16))
            x, y = (idx % W) * 16, (idx // W) * 16
            canvas.alpha_composite(tile_cache[tid], (x, y))
    return canvas


def render_kit_sheet(kits: list[dict], filename: str) -> str:
    S = 2
    pad = 8
    items = [(k, BL.reassemble(k, SHEET, TPR)) for k in kits]
    Wd = 1280
    x = y = pad
    rowh = 0
    place = []
    for k, im in sorted(items, key=lambda t: -t[1].height):
        w, h = im.width * S, im.height * S + 14
        if x + w + pad > Wd:
            x, y, rowh = pad, y + rowh + pad, 0
        place.append((x, y, k, im))
        x += w + pad
        rowh = max(rowh, h)
    sheet = Image.new("RGBA", (Wd, max(64, y + rowh + pad)), (42, 38, 64, 255))
    dr = ImageDraw.Draw(sheet)
    for x0, y0, k, im in place:
        dr.text((x0, y0), k["id"].replace("mu-", ""), fill=(252, 250, 244, 255), font=FONT)
        sheet.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (x0, y0 + 14))
    sheet.save(IMG_DIR / filename, optimize=True)
    return URL(filename)


def generate_live_scenes() -> dict:
    out_json = Path("/tmp/mu-refs-scenes.json")
    ts_code = """
import fs from "node:fs";
import { createBlankProject } from "./src/project/defaults.ts";
import { composeMurimWuxia, murimPaletteFromTileset } from "./src/project/murimWuxiaComposer.ts";
import { BUILD_HAND_INTERIOR_ROOM_TOOL } from "./src/editor/tools/handInteriorTools.ts";

const p = createBlankProject();
const ts = p.tilesets["murim_wuxia"];
const pal = murimPaletteFromTileset(ts);

const outdoor: Record<string, unknown> = {};
for (const [key, style, w, h, seed] of [
  ["sect-mountain", "sect_mountain", 54, 46, 1],
  ["scholar-quarter", "scholar_quarter", 52, 40, 1],
] as const) {
  const r = composeMurimWuxia({ width: w, height: h, style, seed }, pal);
  outdoor[key] = { style, width: w, height: h, seed, ...r };
}

const indoor: Record<string, unknown> = {};
for (const prog of ["mu-inn-1f", "mu-sect-hall"] as const) {
  const res = BUILD_HAND_INTERIOR_ROOM_TOOL.run(p, {
    tileset: "murim_wuxia",
    name: prog,
    layout: { program: prog, seed: 1 },
  });
  const mapId = (res.data as { mapId: string }).mapId;
  const m = p.maps[mapId]!;
  indoor[prog] = {
    program: prog,
    width: m.width,
    height: m.height,
    lower: m.lowerTiles,
    lowerOverlay: m.lowerOverlayTiles ?? [],
    upper: m.upperTiles,
    upperOverlay: m.upperOverlayTiles ?? [],
  };
}
fs.writeFileSync("/tmp/mu-refs-scenes.json", JSON.stringify({ outdoor, indoor }));
"""
    subprocess.run(["bun", "-e", ts_code], cwd=ROOT, check=True)
    return json.loads(out_json.read_text(encoding="utf-8"))


def validate_outdoor(d: dict) -> list[tuple[str, str, int, int]]:
    W, H = d["width"], d["height"]
    errs: list[tuple[str, str, int, int]] = []
    walk = lambda x, y: 0 <= x < W and 0 <= y < H and cell_ok(d["lower"][y * W + x], d["upper"][y * W + x])
    kit_wh = {k["id"]: (k["width"], k["height"]) for k in DATA["structureKits"]}
    rects = [(b["name"], b["rect"]) for b in d["buildings"]]
    for pr in d["props"]:
        kw, kh = kit_wh[pr["kit"]]
        rects.append((pr["kit"], {"x": pr["x"], "y": pr["y"], "w": kw, "h": kh}))
    for name, r in rects:
        if r["x"] < 0 or r["y"] < 0 or r["x"] + r["w"] > W or r["y"] + r["h"] > H:
            errs.append(("E_BOUNDS", name, r["x"], r["y"]))
    nb = len(d["buildings"])
    for i in range(nb):
        n1, a = rects[i]
        for n2, b in rects[i + 1:]:
            if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + b["h"] and b["y"] < a["y"] + a["h"]:
                errs.append(("E_OVERLAP", f"{n1}/{n2}", b["x"], b["y"]))
    s = d["start"]
    seen = {(s["x"], s["y"])} if walk(s["x"], s["y"]) else set()
    q = list(seen)
    while q:
        x, y = q.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in seen and walk(*n):
                seen.add(n)
                q.append(n)
    for b in d["buildings"]:
        for c in b["doors"]:
            if walk(c["x"], c["y"]):
                errs.append(("E_DOOR_CELL_OPEN", b["name"], c["x"], c["y"]))
        for c in b["access"]:
            if not walk(c["x"], c["y"]):
                errs.append(("E_DOOR_ACCESS_BLOCKED", b["name"], c["x"], c["y"]))
            elif (c["x"], c["y"]) not in seen:
                errs.append(("E_DOOR_UNREACHABLE", b["name"], c["x"], c["y"]))
    return errs


def stamp_kit(d: dict, kit_id: str, x: int, y: int) -> dict:
    k = next(k for k in DATA["structureKits"] if k["id"] == kit_id)
    W, H = d["width"], d["height"]
    for r, row in enumerate(k["rows"]):
        for c in range(k["width"]):
            X, Y = x + c, y + r
            if not (0 <= X < W and 0 <= Y < H):
                continue
            if row["tiles"][c] >= 0:
                d["lower"][Y * W + X] = row["tiles"][c]
            if row["upperTiles"][c] >= 0:
                d["upper"][Y * W + X] = row["upperTiles"][c]
    return k


def build_outdoor_tampers(d: dict) -> list[tuple[str, str, dict, list[tuple[int, int, int, int]]]]:
    out = []
    b0 = d["buildings"][0]
    # 1) 문 앞 접근칸 막힘
    t1 = json.loads(json.dumps(d))
    a = b0["access"][0]
    stamp_kit(t1, "mu-nat-taihu-rock", a["x"], a["y"] - 2)
    t1["props"].append({"kit": "mu-nat-taihu-rock", "x": a["x"], "y": a["y"] - 2})
    out.append(("door-blocked", f"{b0['name']} 문 앞 접근칸 ({a['x']},{a['y']})에 태호석 배치", t1, [(a["x"], a["y"] - 2, 2, 3)]))
    # 2) 건물 맵 밖 이탈
    t2 = json.loads(json.dumps(d))
    bb = t2["buildings"][-1]
    bb["rect"]["x"] = d["width"] - 2
    out.append(("bounds", f"{bb['name']}을 오른쪽 경계 밖({bb['rect']['x']},{bb['rect']['y']})으로 밀어냄", t2, [(bb["rect"]["x"], bb["rect"]["y"], 2, bb["rect"]["h"])]))
    # 3) 건물 겹침
    t3 = json.loads(json.dumps(d))
    b1, b2 = t3["buildings"][0], t3["buildings"][1]
    b2["rect"]["x"] = b1["rect"]["x"] + 1
    b2["rect"]["y"] = b1["rect"]["y"]
    out.append(("overlap", f"{b2['name']}을 {b1['name']} 위({b2['rect']['x']},{b2['rect']['y']})에 겹쳐 찍음", t3, [(b2["rect"]["x"], b2["rect"]["y"], b2["rect"]["w"], b2["rect"]["h"])]))
    # 4) 운하로 가로막고 다리 제거(시작 칸에서 북쪽 전각 고립)
    t4 = json.loads(json.dumps(d))
    W = t4["width"]
    water_tid = next(g["tileIds"][0] for g in DATA["tileGroups"] if g["id"] == "mu:mu-water-a")
    ry = d["height"] // 2
    for x in range(W):
        t4["lower"][ry * W + x] = water_tid
        t4["upper"][ry * W + x] = -1
    out.append(("unreachable", f"y={ry} 줄을 다리 없는 물줄기로 가로막아 북쪽 전각 고립", t4, [(0, ry, W, 1)]))
    return out


def main() -> None:
    outdoor_kits = [k for k in DATA["structureKits"] if k.get("learnedFrom") == "pack-preset"]
    indoor_kits = [k for k in DATA["structureKits"] if k.get("learnedFrom") == "db-authored"]
    out_kits_url = render_kit_sheet(outdoor_kits, "outdoor-kits.png")
    in_kits_url = render_kit_sheet(indoor_kits, "indoor-kits.png")

    scenes = generate_live_scenes()

    # 1. Outdoor native 1x examples + validation
    out_example_docs = []
    out_images = [
        {"id": "mu-img-outdoor-kits", "name": "outdoor-kits.png", "caption": f"무림 강호 야외 키트 {len(outdoor_kits)}종 2배율 도감(Carbon Medium 잠금 팔레트).", "dataUrl": out_kits_url},
    ]
    for key, _style, W, H, _seed, title in OUTDOOR_EXAMPLES:
        d = scenes["outdoor"][key]
        errs = validate_outdoor(d)
        assert not errs, f"Outdoor example {key} failed validation: {errs}"
        fname = f"outdoor-{key}.png"
        render_layers(W, H, [d["lower"], d["upper"]]).save(IMG_DIR / fname, optimize=True)
        out_images.append({
            "id": f"mu-img-{key}",
            "name": fname,
            "caption": f"{title} — compose_murim_wuxia_map 실제 출력 원본 해상도 {W * 16}×{H * 16}px.",
            "dataUrl": URL(fname),
        })
        doors_md = "\n".join(
            f"- {b['name']}(`{b['kit']}`, {b['rect']['x']},{b['rect']['y']} {b['rect']['w']}×{b['rect']['h']}): 문 칸 {[(c['x'], c['y']) for c in b['doors']]} · 접근칸 {[(c['x'], c['y']) for c in b['access']]}"
            for b in d["buildings"]
        )
        props_cnt = collections.Counter(p["kit"] for p in d["props"])
        ex_md = "\n".join([
            f"# murim_wuxia 완성 예제 · {title}",
            "",
            HEAD,
            "",
            f"입력 → 전체 하위/상위 정답 배열 → 원본 해상도 완성 그림(`{fname}`). 검증기 오류: 0건.",
            "",
            "## 입력",
            f"`compose_murim_wuxia_map({{ style: \"{d['style']}\", seed: {d['seed']} }})` ({W}×{H} 맵, 시작 칸 ({d['start']['x']},{d['start']['y']}))",
            "",
            "## 건물·문·접근칸",
            doors_md,
            "",
            f"## 소품 {sum(props_cnt.values())}개",
            ", ".join(f"`{k}`×{n}" for k, n in props_cnt.most_common()),
            "",
            f"## 정답 배열 (폭 {W} × 높이 {H}, 행 우선)",
            "아래층 `lowerTiles`:",
            "```json",
            arr(d["lower"]),
            "```",
            "위층 `upperTiles`(-1 = 비움):",
            "```json",
            arr(d["upper"]),
            "```",
        ])
        out_example_docs.append({"id": f"mu-ex-{key}", "name": f"murim_wuxia 야외 완성 예제 · {title}", "markdown": ex_md})

    # 2. Outdoor normal/error side-by-side comparison
    base_out = scenes["outdoor"]["sect-mountain"]
    out_err_rows = []
    out_err_pics = [render_layers(base_out["width"], base_out["height"], [base_out["lower"], base_out["upper"]])]
    for kind, desc, tampered, boxes in build_outdoor_tampers(base_out):
        errs = validate_outdoor(tampered)
        assert errs, f"Tamper {kind} was not caught!"
        out_err_rows.append((kind, desc, errs))
        im = render_layers(tampered["width"], tampered["height"], [tampered["lower"], tampered["upper"]])
        dr = ImageDraw.Draw(im)
        for bx, by, bw, bh in boxes:
            dr.rectangle([bx * 16, by * 16, (bx + bw) * 16 - 1, (by + bh) * 16 - 1], outline=(255, 36, 36, 255), width=3)
        out_err_pics.append(im)
    tw, th = out_err_pics[0].width // 2, out_err_pics[0].height // 2
    out_cmp = Image.new("RGBA", (tw * 3 + 16, th * 2 + 8), (20, 18, 28, 255))
    for i, im in enumerate(out_err_pics[:5]):
        out_cmp.paste(im.resize((tw, th), Image.NEAREST), ((i % 3) * (tw + 8), (i // 3) * (th + 8)))
    out_cmp.save(IMG_DIR / "outdoor-err-compare.png", optimize=True)
    out_images.append({
        "id": "mu-img-outdoor-errors",
        "name": "outdoor-err-compare.png",
        "caption": "명문정파 본산 정상 출력(왼쪽 위)과 변조 오류 4종 나란히 비교(빨간 테두리 = 오류 발생 위치).",
        "dataUrl": URL("outdoor-err-compare.png"),
    })
    out_err_md = "\n".join([
        "# murim_wuxia 야외 · 정상/오류 나란히 비교 (변조 검출)",
        "",
        HEAD,
        "",
        "명문정파 본산 예제를 변조해 구조·통행 검증기가 잡아내는 코드와 좌표를 대조한 표다 (`outdoor-err-compare.png` 빨간 테두리).",
        "",
        "| 변조 내용 | 검출 코드 | 첫 오류 (코드, 대상, x, y) |",
        "|---|---|---|",
        *[f"| {desc} | {', '.join(sorted({e[0] for e in errs}))} | `{errs[0]}` |" for _, desc, errs in out_err_rows],
    ])

    # 3. Outdoor howto & full kit array dictionary
    howto_md = "\n".join([
        "# murim_wuxia · 무림 강호 야외 배치 — 순서와 규칙 (먼저 읽는다)",
        "",
        HEAD,
        "",
        "## 야외 구성기 (`compose_murim_wuxia_map`)",
        "- `create_map({ name, tilesetId: \"murim_wuxia\", width: 54, height: 46 })` 후 `compose_murim_wuxia_map({ mapId, style, seed })` 한 번으로 짠다.",
        "- `style`: `sect_mountain`(명문정파 본산) · `jianghu_town`(강호 객잔 거리) · `bamboo_hermitage`(죽림·도화 은거지) · `martial_dojo`(무관·비무대) · `scholar_quarter`(강남 사합원 상점가) · `demon_sanctum`(마교 혈마전 총단).",
        "- 모든 건물은 남향이며 문 칸(`doors`)은 막힘, 바로 아래 접근칸(`access`)은 걸을 수 있는 바닥이다. 실내 이음은 `link_murim_wuxia_interior` 또는 `create_transfer_pair` 를 쓴다.",
        "- 완성 정답 배열 예제(`mu-ex-sect-mountain`, `mu-ex-scholar-quarter`)와 정상/오류 비교(`mu-errors`, `outdoor-err-compare.png`)를 함께 참고한다.",
    ])

    dict_lines = [
        "# murim_wuxia · 야외 바닥 & 조립 키트 전체 배열 사전",
        "",
        HEAD,
        "",
        "## 1칸 바닥 조각",
        "| 이름 | 조각 id | 칸 번호 | 통행 |",
        "|---|---|---|---|",
    ]
    for g in DATA["tileGroups"]:
        if len(g["tileIds"]) == 1 and g["id"].startswith("mu:mu-") and g["role"] == "terrain":
            t = g["tileIds"][0]
            dict_lines.append(f"| {g['name']} | `{g['id'][3:]}` | {t} | {'걷는다' if passable(t) else '막힘'} |")
    dict_lines.append("\n## 다중 칸 조립 키트 전체 배열 (`stamp_tileset_object`)")
    for k in outdoor_kits:
        t_rows = [r["tiles"] for r in k["rows"]]
        u_rows = [r["upperTiles"] for r in k["rows"]]
        ent = next((p for p in (k.get("parts") or []) if p.get("kind") == "entrance"), None)
        ent_txt = f" · 문 칸 dx={ent['dx']}..{ent['dx'] + ent.get('w', 1) - 1}, dy={k['height'] - 1}(막힘)" if ent else ""
        dict_lines.append(
            f"### `{k['id']}` {k['name']} — {k['width']}×{k['height']}{ent_txt}\n"
            f"- {k['ai']['description'][:160]}\n"
            f"- 아래층 `tiles` = `{arr(t_rows)}`\n"
            f"- 위층 `upperTiles` = `{arr(u_rows)}`"
        )

    # 4. Indoor native 1x examples + full lower/upper arrays + normal/error comparison
    in_images = [
        {"id": "mu-img-indoor-kits", "name": "indoor-kits.png", "caption": f"무림 강호 실내 가구 키트 {len(indoor_kits)}종 2배율 도감(Carbon Medium 잠금 팔레트).", "dataUrl": in_kits_url},
    ]
    in_example_docs = []
    for prog, title in INDOOR_EXAMPLES:
        sc = scenes["indoor"][prog]
        iW, iH = sc["width"], sc["height"]
        fname = f"interior-{prog}.png"
        im = render_layers(iW, iH, [sc["lower"], sc["lowerOverlay"], sc["upper"], sc["upperOverlay"]])
        im.save(IMG_DIR / fname, optimize=True)
        in_images.append({
            "id": f"mu-img-interior-{prog}",
            "name": fname,
            "caption": f"{title} — build_hand_interior_room 실제 출력 원본 해상도 {iW * 16}×{iH * 16}px.",
            "dataUrl": URL(fname),
        })
        in_ex_md = "\n".join([
            f"# murim_wuxia 실내 완성 예제 · {title}",
            "",
            HEAD,
            "",
            f"입력 → 전체 하위/상위 정답 배열 → 원본 해상도 완성 그림(`{fname}`).",
            "",
            "## 입력",
            f"`build_hand_interior_room({{ tileset: \"murim_wuxia\", name: \"{prog}\", layout: {{ program: \"{prog}\", seed: 1 }} }})` ({iW}×{iH} 맵)",
            "",
            f"## 정답 배열 (폭 {iW} × 높이 {iH}, 행 우선)",
            "아래층 `lowerTiles`:",
            "```json",
            arr(sc["lower"]),
            "```",
            "아래 덧층 `lowerOverlayTiles`:",
            "```json",
            arr(sc["lowerOverlay"]),
            "```",
            "위층 `upperTiles`:",
            "```json",
            arr(sc["upper"]),
            "```",
            "위 덧층 `upperOverlayTiles`:",
            "```json",
            arr(sc["upperOverlay"]),
            "```",
        ])
        in_example_docs.append({"id": f"mu-interior-ex-{prog}", "name": f"murim_wuxia 실내 완성 예제 · {title}", "markdown": in_ex_md})

    # Indoor normal vs error side-by-side image
    inn_sc = scenes["indoor"]["mu-inn-1f"]
    iW, iH = inn_sc["width"], inn_sc["height"]
    inn_ok_im = render_layers(iW, iH, [inn_sc["lower"], inn_sc["lowerOverlay"], inn_sc["upper"], inn_sc["upperOverlay"]])
    # Tamper: stamp a solid chest directly on the south exit threshold
    inn_bad = json.loads(json.dumps(inn_sc))
    exit_xs = [x for x in range(iW) if cell_ok(inn_bad["lower"][(iH - 1) * iW + x], inn_bad["upper"][(iH - 1) * iW + x])]
    ex0 = exit_xs[0]
    chest_kit = next(k for k in indoor_kits if k["id"] == "mu-in-treasure-chest")
    for ry, row in enumerate(chest_kit["rows"]):
        for cx, tid in enumerate(row["upperTiles"]):
            X, Y = ex0 + cx, iH - 2 + ry
            if 0 <= X < iW and 0 <= Y < iH and tid >= 0:
                inn_bad["upper"][Y * iW + X] = tid
    inn_bad_im = render_layers(iW, iH, [inn_bad["lower"], inn_bad["lowerOverlay"], inn_bad["upper"], inn_bad["upperOverlay"]])
    dr_in = ImageDraw.Draw(inn_bad_im)
    dr_in.rectangle([ex0 * 16, (iH - 2) * 16, (ex0 + 2) * 16 - 1, iH * 16 - 1], outline=(255, 36, 36, 255), width=2)
    in_cmp = Image.new("RGBA", (iW * 16 * 2 + 12, iH * 16), (20, 18, 28, 255))
    in_cmp.paste(inn_ok_im, (0, 0))
    in_cmp.paste(inn_bad_im, (iW * 16 + 12, 0))
    in_cmp.save(IMG_DIR / "interior-err-compare.png", optimize=True)
    in_images.append({
        "id": "mu-img-interior-errors",
        "name": "interior-err-compare.png",
        "caption": "객잔 1층 실내 정상 출력(왼쪽)과 남쪽 출입구 틈 막힘 오류(오른쪽 빨간 테두리) 나란히 비교.",
        "dataUrl": URL("interior-err-compare.png"),
    })
    in_err_md = "\n".join([
        "# murim_wuxia 실내 · 정상/오류 나란히 비교",
        "",
        HEAD,
        "",
        "왼쪽은 `build_hand_interior_room` 정상 출력이고, 오른쪽은 남쪽 출입구 틈(`y = H-1`) 바로 위에 막힘 가구(`mu-in-treasure-chest`)를 잘못 얹어 출입구가 막힌 오류(`E_EXIT_BLOCKED`)다 (`interior-err-compare.png`).",
        "- 규칙: 남쪽 출입구 틈과 그 바로 위 2칸은 항상 비워 두며, 벽 걸이/벽장 가구(`snap: \"wall-north\"`)는 북쪽 벽 아래 줄에만 놓는다.",
    ])

    fl_txt = ", ".join(f"`{k}`({v['ko']})" for k, v in RSPEC["floors"].items())
    wl_txt = ", ".join(f"`{k}`({v['ko']})" for k, v in RSPEC["walls"].items())
    ob_txt = ", ".join(f"`{k}`({v['ko']})" for k, v in RSPEC["objects"].items())
    indoor_md = "\n".join([
        "# murim_wuxia · 무림 강호 실내 방 짓기 (`build_hand_interior_room`)",
        "",
        HEAD,
        "",
        "- 실내 짓기: `build_hand_interior_room({ tileset: \"murim_wuxia\", name, floor: \"mu-in-floor-wood\", wall: \"mu-in-wall-inn\", layout: { program: \"mu-inn-1f\" } })`.",
        f"- 바닥(`floor`): {fl_txt}.",
        f"- 벽면(`wall`): {wl_txt}.",
        "- 방 구성(`layout.program`): `mu-inn-1f`(객잔 1층) · `mu-quarters`(사합원 침실·서재) · `mu-sect-hall`(문파 대전·장경각) · `mu-dojo`(무관 실내) · `mu-elixir-hall`(약왕곡 단약방) · `mu-shop`(강호 병기점·전장).",
        f"- 가구(`objects`, {len(RSPEC['objects'])}종): {ob_txt}.",
    ])

    refs = [
        {
            "id": "mu-outdoor",
            "name": "murim_wuxia · 무림 강호 야외 (순서 · 사전 · 완성 예제 2 · 변조 오류)",
            "description": "명문정파 본산·강호 객잔 거리·죽림 은거지·무관·강남 사합원·마교 총단 구성법, 전체 키트 배열 사전, 원본 해상도 완성 예제와 정상/오류 비교.",
            "documents": [
                {"id": "mu-howto", "name": "murim_wuxia 야외 · 배치 순서와 규칙(먼저 읽는다)", "markdown": howto_md},
                {"id": "mu-dictionary", "name": "murim_wuxia 야외 · 바닥 & 조립 키트 전체 배열 사전", "markdown": "\n".join(dict_lines)},
                *out_example_docs,
                {"id": "mu-errors", "name": "murim_wuxia 야외 · 정상/오류 나란히 비교", "markdown": out_err_md},
            ],
            "images": out_images,
        },
        {
            "id": "mu-interior",
            "name": "murim_wuxia · 무림 강호 실내 (방 짓기 · 완성 예제 2 · 정상/오류 비교)",
            "description": "객잔·대전·장경각·무관·단약방·사합원 실내 방 구성 규칙, 원본 해상도 완성 배열 예제 2종, 정상/오류 비교.",
            "documents": [
                {"id": "mu-interior-howto", "name": "murim_wuxia 실내 · 방 짓기 규칙과 가구 목록", "markdown": indoor_md},
                *in_example_docs,
                {"id": "mu-interior-errors", "name": "murim_wuxia 실내 · 정상/오류 나란히 비교", "markdown": in_err_md},
            ],
            "images": in_images,
        },
    ]
    OUT.write_text(json.dumps(refs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} (docs={sum(len(c['documents']) for c in refs)}, images={sum(len(c['images']) for c in refs)})")


if __name__ == "__main__":
    main()
