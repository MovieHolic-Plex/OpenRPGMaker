#!/usr/bin/env python3
"""wizarding_world v2 참고문서 굽기 — AI-REFERENCE-CONTRACT 필수 항목(입력→전체 하위/상위 정답 배열→원본 해상도 완성 그림 + 정상/오류 나란한 그림)을
실제 구성기(src/project/wizardingWorldComposer.ts) 및 실내 방 짓기 도구(build_hand_interior_room) 출력에서 기계적으로 생성한다.

  python3 scripts/content/wizarding/bake_wz_v2.py && python3 scripts/content/wizarding/bake_refs_wz_v2.py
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

DATA = json.loads((ROOT / "src/assets/wizardingWorldTileset.json").read_text(encoding="utf-8"))
RSPEC = json.loads((ROOT / "src/assets/wizardingRoomSpec.json").read_text(encoding="utf-8"))
CHARS = json.loads((ROOT / "src/assets/wizardingCharsets.json").read_text(encoding="utf-8"))
SHEET = Image.open(ROOT / "public/assets/wizarding-world/wizarding-world-chipset.png").convert("RGBA")
TPR = DATA["tilesPerRow"]
N = DATA["count"]
IMG_DIR = ROOT / "public/assets/wizarding-world-references"
IMG_DIR.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "src/assets/wizardingWorldReferences.json"
FONT = ImageFont.truetype("/usr/share/fonts/truetype/nanum/NanumSquareB.ttf", 11)
URL = lambda name: f"/assets/wizarding-world-references/{name}"

HEAD = (
    f"tilesetId `wizarding_world` · 그림 `public/assets/wizarding-world/wizarding-world-chipset.png`"
    f"(텍스처 `tex_wizarding_world`, **{N}칸**, 16px 칸, 시트 {TPR * 16}×{math.ceil(N / TPR) * 16}px, 한 줄 **{TPR}칸**). "
    "계열 `oprn-wizard` — 다른 칩셋(버들항·일본 도시·조선·무림)의 칸 번호와 섞지 않는다. "
    "신규 Carbon Medium v2 + Phase 7 키트 79종은 잠긴 `fable-city.json` 3/4 탑뷰 규격을 따른다."
)

OUTDOOR_EXAMPLES = [
    ("castle-courtyard", "castle_courtyard", 54, 44, 1, "호그와트 고딕 성채 중정 54×44"),
    ("hogsmeade-village", "hogsmeade_village", 56, 42, 1, "호그스미드 눈 덮인 마법 상점가 56×42"),
    ("quidditch-pitch", "quidditch_pitch", 54, 42, 1, "야외 퀴디치 경기장 54×42"),
]
INDOOR_EXAMPLES = [
    ("wz-great-hall", "대연회장 & 초상화 회랑 실내"),
    ("wz-honeydukes", "허니듀크 마법 과자점 & 포장실 실내"),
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
    sheet = Image.new("RGBA", (Wd, max(64, y + rowh + pad)), (36, 34, 52, 255))
    dr = ImageDraw.Draw(sheet)
    for x0, y0, k, im in place:
        label = k["id"].replace("wz-v2-", "").replace("wz-v5-", "v5-").replace("wz-ogv2-", "p7-")
        dr.text((x0, y0), label[:22], fill=(252, 250, 244, 255), font=FONT)
        sheet.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (x0, y0 + 14))
    sheet.save(IMG_DIR / filename, optimize=True)
    return URL(filename)


def generate_live_scenes() -> dict:
    out_json = Path("/tmp/wz-v2-refs-scenes.json")
    ts_code = """
import fs from "node:fs";
import { createBlankProject } from "./src/project/defaults.ts";
import { composeWizardingWorld, wizardingPaletteFromTileset } from "./src/project/wizardingWorldComposer.ts";
import { BUILD_HAND_INTERIOR_ROOM_TOOL } from "./src/editor/tools/handInteriorTools.ts";

const p = createBlankProject();
const ts = p.tilesets["wizarding_world"]!;
const pal = wizardingPaletteFromTileset(ts);

const outdoor: Record<string, unknown> = {};
for (const [key, style, w, h, seed] of [
  ["castle-courtyard", "castle_courtyard", 54, 44, 1],
  ["hogsmeade-village", "hogsmeade_village", 56, 42, 1],
  ["quidditch-pitch", "quidditch_pitch", 54, 42, 1],
] as const) {
  const r = composeWizardingWorld({ width: w, height: h, style, seed }, pal);
  outdoor[key] = { style, width: w, height: h, seed, ...r };
}

const indoor: Record<string, unknown> = {};
for (const prog of ["wz-great-hall", "wz-honeydukes"] as const) {
  const res = BUILD_HAND_INTERIOR_ROOM_TOOL.run(p, {
    tileset: "wizarding_world",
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
fs.writeFileSync("/tmp/wz-v2-refs-scenes.json", JSON.stringify({ outdoor, indoor }));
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


def clear_rect_to_ground(d: dict, r: dict, ground_tid: int) -> None:
    W, H = d["width"], d["height"]
    for ry in range(r["h"]):
        for rx in range(r["w"]):
            X, Y = r["x"] + rx, r["y"] + ry
            if 0 <= X < W and 0 <= Y < H:
                d["lower"][Y * W + X] = ground_tid
                d["upper"][Y * W + X] = -1


def validate_indoor(sc: dict) -> list[tuple[str, int, int]]:
    W, H = sc["width"], sc["height"]
    layers = [sc["lower"], sc["lowerOverlay"], sc["upper"], sc["upperOverlay"]]

    def walk_cell(x: int, y: int) -> bool:
        idx = y * W + x
        lo = sc["lower"][idx]
        if lo < 0 or not passable(lo):
            return False
        for ov in layers[1:]:
            if idx < len(ov):
                t = ov[idx]
                if t >= 0 and not star(t) and not passable(t):
                    return False
        return True

    errs: list[tuple[str, int, int]] = []
    # Check south exit row (y = H - 1) and entry row immediately above (y = H - 2)
    exit_xs = [x for x in range(W) if sc["lower"][(H - 1) * W + x] != RSPEC["void"] and passable(sc["lower"][(H - 1) * W + x])]
    if not exit_xs:
        errs.append(("E_NO_EXIT", W // 2, H - 1))
        return errs
    for x in exit_xs:
        if not walk_cell(x, H - 1):
            errs.append(("E_EXIT_BLOCKED", x, H - 1))
        elif H >= 2 and not walk_cell(x, H - 2):
            errs.append(("E_EXIT_BLOCKED", x, H - 2))
    return errs


def build_outdoor_tampers(d: dict) -> list[tuple[str, str, dict, list[tuple[int, int, int, int]]]]:
    out = []
    grass_tid = next(g["tileIds"][0] for g in DATA["tileGroups"] if g["id"] == "wz:wz-v3-ter-highland-grass")
    b0 = d["buildings"][0]
    # 1) 문 앞 접근칸 막힘
    t1 = json.loads(json.dumps(d))
    a = b0["access"][0]
    stamp_kit(t1, "wz-v2-prop-courtyard-fountain", a["x"] - 1, a["y"] - 3)
    t1["props"].append({"kit": "wz-v2-prop-courtyard-fountain", "x": a["x"] - 1, "y": a["y"] - 3})
    out.append(("door-blocked", f"{b0['name']} 문 앞 접근칸 ({a['x']},{a['y']})에 석조 분수대 배치", t1, [(a["x"] - 1, a["y"] - 3, 4, 4)]))
    # 2) 건물 맵 밖 이탈 (실제 타일 배열도 함께 이동)
    t2 = json.loads(json.dumps(d))
    bb = t2["buildings"][-1]
    clear_rect_to_ground(t2, bb["rect"], grass_tid)
    bb["rect"]["x"] = d["width"] - 2
    stamp_kit(t2, bb["kit"], bb["rect"]["x"], bb["rect"]["y"])
    out.append(("bounds", f"{bb['name']}을 오른쪽 경계 밖({bb['rect']['x']},{bb['rect']['y']})으로 밀어냄", t2, [(bb["rect"]["x"], bb["rect"]["y"], 2, bb["rect"]["h"])]))
    # 3) 건물 겹침 (실제 타일 배열도 함께 이동)
    t3 = json.loads(json.dumps(d))
    b1, b2 = t3["buildings"][0], t3["buildings"][1]
    clear_rect_to_ground(t3, b2["rect"], grass_tid)
    b2["rect"]["x"] = b1["rect"]["x"] + 1
    b2["rect"]["y"] = b1["rect"]["y"]
    stamp_kit(t3, b2["kit"], b2["rect"]["x"], b2["rect"]["y"])
    out.append(("overlap", f"{b2['name']}을 {b1['name']} 위({b2['rect']['x']},{b2['rect']['y']})에 겹쳐 찍음", t3, [(b2["rect"]["x"], b2["rect"]["y"], b2["rect"]["w"], b2["rect"]["h"])]))
    # 4) 검은 호수 물줄기로 가로막고 다리 제거(시작 칸에서 북쪽 본관 고립)
    t4 = json.loads(json.dumps(d))
    W = t4["width"]
    water_tid = next(g["tileIds"][0] for g in DATA["tileGroups"] if g["id"] == "wz:wz-v3-at-black-lake")
    ry = d["height"] // 2
    for x in range(W):
        t4["lower"][ry * W + x] = water_tid
        t4["upper"][ry * W + x] = -1
    out.append(("unreachable", f"y={ry} 줄을 다리 없는 검은 호수 수면으로 가로막아 북쪽 본관 고립", t4, [(0, ry, W, 1)]))
    return out


def main() -> None:
    active_kits = [k for k in DATA["structureKits"] if k["id"].startswith(("wz-v2-", "wz-v4-", "wz-v5-", "wz-ogv2-"))]
    outdoor_kits = [k for k in active_kits if "실내" not in (k.get("ai", {}).get("tags") or [])]
    indoor_kits = [k for k in active_kits if "실내" in (k.get("ai", {}).get("tags") or [])]

    out_kits_url = render_kit_sheet(outdoor_kits, "v2-outdoor-kits.png")
    in_kits_url = render_kit_sheet(indoor_kits, "v2-indoor-kits.png")

    SHEET.save(IMG_DIR / "sheet.png", optimize=True)

    scenes = generate_live_scenes()

    # 1. Outdoor native 1x examples + validation
    out_example_docs = []
    out_images = [
        {"id": "wz-img-sheet", "name": "sheet.png", "caption": f"시트 전체(원본 해상도 {SHEET.width}×{SHEET.height}px, {N}칸).", "dataUrl": URL("sheet.png")},
        {"id": "wz-img-outdoor-kits", "name": "v2-outdoor-kits.png", "caption": f"마법학교·호그스미드 Carbon 야외 키트 {len(outdoor_kits)}종 2배율 도감.", "dataUrl": out_kits_url},
    ]
    for key, _style, W, H, _seed, title in OUTDOOR_EXAMPLES:
        d = scenes["outdoor"][key]
        errs = validate_outdoor(d)
        assert not errs, f"Outdoor example {key} failed validation: {errs}"
        fname = f"v2-outdoor-{key}.png"
        render_layers(W, H, [d["lower"], d["upper"]]).save(IMG_DIR / fname, optimize=True)
        out_images.append({
            "id": f"wz-img-{key}",
            "name": fname,
            "caption": f"{title} — compose_wizarding_world_map 실제 출력 원본 해상도 {W * 16}×{H * 16}px.",
            "dataUrl": URL(fname),
        })
        doors_md = "\n".join(
            f"- {b['name']}(`{b['kit']}`, {b['rect']['x']},{b['rect']['y']} {b['rect']['w']}×{b['rect']['h']}): 문 칸 {[(c['x'], c['y']) for c in b['doors']]} · 접근칸 {[(c['x'], c['y']) for c in b['access']]}"
            for b in d["buildings"]
        )
        props_cnt = collections.Counter(p["kit"] for p in d["props"])
        ex_md = "\n".join([
            f"# wizarding_world 완성 예제 · {title}",
            "",
            HEAD,
            "",
            f"입력 → 전체 하위/상위 정답 배열 → 원본 해상도 완성 그림(`{fname}`). 검증기 오류: 0건.",
            "",
            "## 입력",
            f"`compose_wizarding_world_map({{ style: \"{d['style']}\", seed: {d['seed']} }})` ({W}×{H} 맵, 시작 칸 ({d['start']['x']},{d['start']['y']}))",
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
        out_example_docs.append({"id": f"wz-ex-{key}", "name": f"마법학교 야외 완성 예제 · {title}", "markdown": ex_md})

    # 2. Outdoor normal/error side-by-side comparison
    base_out = scenes["outdoor"]["castle-courtyard"]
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
    out_cmp.save(IMG_DIR / "v2-outdoor-err-compare.png", optimize=True)
    out_images.append({
        "id": "wz-img-outdoor-errors",
        "name": "v2-outdoor-err-compare.png",
        "caption": "호그와트 성채 중정 정상 출력(왼쪽 위)과 변조 오류 4종 나란히 비교(빨간 테두리 = 오류 발생 위치).",
        "dataUrl": URL("v2-outdoor-err-compare.png"),
    })
    out_err_md = "\n".join([
        "# wizarding_world 야외 · 정상/오류 나란히 비교 (변조 검출)",
        "",
        HEAD,
        "",
        "호그와트 고딕 성채 중정 예제를 변조해 구조·통행 검증기가 잡아내는 코드와 좌표를 대조한 표다 (`v2-outdoor-err-compare.png` 빨간 테두리).",
        "",
        "| 변조 내용 | 검출 코드 | 첫 오류 (코드, 대상, x, y) |",
        "|---|---|---|",
        *[f"| {desc} | {', '.join(sorted({e[0] for e in errs}))} | `{errs[0]}` |" for _, desc, errs in out_err_rows],
    ])

    howto_md = "\n".join([
        "# wizarding_world · 마법학교·호그스미드 야외 배치 — 순서와 규칙 (먼저 읽는다)",
        "",
        HEAD,
        "",
        "## 야외 구성기 (`compose_wizarding_world_map`)",
        "- `create_map({ name, tilesetId: \"wizarding_world\", width: 54, height: 44 })` 후 `compose_wizarding_world_map({ mapId, style, seed })` 한 번으로 짠다.",
        "- `style`: `castle_courtyard`(호그와트 성채 중정) · `hogsmeade_village`(호그스미드 눈 덮인 상점가) · `quidditch_pitch`(야외 퀴디치 경기장) · `black_lake`(검은 호수 선착장) · `forbidden_forest`(금지된 숲 가장자리) · `greenhouse_grounds`(약초학 유리온실 단지).",
        "- 모든 건물은 남향이며 문 칸(`doors`)은 막힘, 바로 아래 접근칸(`access`)은 걸을 수 있는 바닥이다. 실내 이음은 `link_wizarding_world_interior` 를 쓴다.",
        "- 타일 조립형 건물 키트(`wz-v5-house-01`~`wz-v5-house-42`, 파츠 `wz-v5-win-*`·`wz-v5-bay-*`·`wz-v5-door-*`·`wz-v5-turret-*`)로 골목 상점·설원 여관·연립 상가·L/ㄴ/T/ㄷ 안뜰 저택·온실을 자유롭게 조립한다.",
        f"- 인물·생물 걷기 칩은 `Wizarding1`~`Wizarding5` ({len(CHARS['characters'])}종, 용도 `wz-characters`)를 이벤트로 배치한다.",
    ])

    dict_lines = [
        "# wizarding_world · Carbon 야외 바닥 & 조립 키트 전체 배열 사전",
        "",
        HEAD,
        "",
        "## 4×4 저대비 바탕 지형 · 47-모양 블롭 오토타일 · v5 모듈형 건축 타일 그룹",
        "| 이름 | 그룹 id | 대표 칸 | 통행 |",
        "|---|---|---|---|",
    ]
    for g in DATA["tileGroups"]:
        if g["id"].startswith(("wz:wz-v3-", "wz:wz-v5-mod-")):
            t = g["tileIds"][0]
            dict_lines.append(f"| {g['name']} | `{g['id']}` | {t} ({len(g['tileIds'])}칸) | {'걷는다' if passable(t) else '막힘'} |")
    dict_lines.append("\n## 다중 칸 야외 조립 키트 전체 배열 (`stamp_tileset_object`)")
    for k in outdoor_kits:
        t_rows = [r["tiles"] for r in k["rows"]]
        u_rows = [r["upperTiles"] for r in k["rows"]]
        ent = next((p for p in (k.get("parts") or []) if p.get("kind") == "entrance"), None)
        ent_txt = f" · 문 칸 dx={ent['dx']}..{ent['dx'] + ent.get('w', 1) - 1}, dy={ent.get('dy', k['height'] - 1)}(막힘)" if ent else ""
        dict_lines.append(
            f"### `{k['id']}` {k['name']} — {k['width']}×{k['height']}{ent_txt}\n"
            f"- {k['ai']['description'][:160]}\n"
            f"- 아래층 `tiles` = `{arr(t_rows)}`\n"
            f"- 위층 `upperTiles` = `{arr(u_rows)}`"
        )

    # 3. Indoor native 1x examples + full lower/upper arrays + normal/error comparison
    in_images = [
        {"id": "wz-img-indoor-kits", "name": "v2-indoor-kits.png", "caption": f"마법학교·호그스미드 Carbon 실내 가구 키트 {len(indoor_kits)}종 2배율 도감.", "dataUrl": in_kits_url},
    ]
    in_example_docs = []
    for prog, title in INDOOR_EXAMPLES:
        sc = scenes["indoor"][prog]
        iW, iH = sc["width"], sc["height"]
        fname = f"v2-interior-{prog}.png"
        im = render_layers(iW, iH, [sc["lower"], sc["lowerOverlay"], sc["upper"], sc["upperOverlay"]])
        im.save(IMG_DIR / fname, optimize=True)
        in_images.append({
            "id": f"wz-img-interior-{prog}",
            "name": fname,
            "caption": f"{title} — build_hand_interior_room 실제 출력 원본 해상도 {iW * 16}×{iH * 16}px.",
            "dataUrl": URL(fname),
        })
        in_ex_md = "\n".join([
            f"# wizarding_world 실내 완성 예제 · {title}",
            "",
            HEAD,
            "",
            f"입력 → 전체 하위/상위 정답 배열 → 원본 해상도 완성 그림(`{fname}`).",
            "",
            "## 입력",
            f"`build_hand_interior_room({{ tileset: \"wizarding_world\", name: \"{prog}\", layout: {{ program: \"{prog}\", seed: 1 }} }})` ({iW}×{iH} 맵)",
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
        in_example_docs.append({"id": f"wz-interior-ex-{prog}", "name": f"마법학교 실내 완성 예제 · {title}", "markdown": in_ex_md})

    # Indoor normal vs error side-by-side image (validated across all 4 layers)
    gh_sc = scenes["indoor"]["wz-great-hall"]
    if validate_indoor(gh_sc):
        raise RuntimeError(f"Normal indoor scene failed validation: {validate_indoor(gh_sc)}")
    iW, iH = gh_sc["width"], gh_sc["height"]
    gh_ok_im = render_layers(iW, iH, [gh_sc["lower"], gh_sc["lowerOverlay"], gh_sc["upper"], gh_sc["upperOverlay"]])
    gh_bad = json.loads(json.dumps(gh_sc))
    exit_xs = [x for x in range(iW) if gh_bad["lower"][(iH - 1) * iW + x] != RSPEC["void"] and passable(gh_bad["lower"][(iH - 1) * iW + x])]
    ex0 = exit_xs[0]
    trunk_kit = next(k for k in indoor_kits if k["id"] == "wz-v2-in-steamer-trunk")
    for ry, row in enumerate(trunk_kit["rows"]):
        for cx in range(trunk_kit["width"]):
            X, Y = ex0 + cx, iH - 2 + ry
            if 0 <= X < iW and 0 <= Y < iH:
                if row["tiles"][cx] >= 0:
                    gh_bad["lower"][Y * iW + X] = row["tiles"][cx]
                if row["upperTiles"][cx] >= 0:
                    gh_bad["upper"][Y * iW + X] = row["upperTiles"][cx]
    in_errs = validate_indoor(gh_bad)
    if not any(code == "E_EXIT_BLOCKED" for code, _, _ in in_errs):
        raise RuntimeError(f"Indoor blocked-exit tamper did not trigger E_EXIT_BLOCKED: {in_errs}")
    first_in_err = next(e for e in in_errs if e[0] == "E_EXIT_BLOCKED")
    gh_bad_im = render_layers(iW, iH, [gh_bad["lower"], gh_bad["lowerOverlay"], gh_bad["upper"], gh_bad["upperOverlay"]])
    dr_in = ImageDraw.Draw(gh_bad_im)
    dr_in.rectangle([ex0 * 16, (iH - 2) * 16, (ex0 + trunk_kit["width"]) * 16 - 1, iH * 16 - 1], outline=(255, 36, 36, 255), width=2)
    in_cmp = Image.new("RGBA", (iW * 16 * 2 + 12, iH * 16), (20, 18, 28, 255))
    in_cmp.paste(gh_ok_im, (0, 0))
    in_cmp.paste(gh_bad_im, (iW * 16 + 12, 0))
    in_cmp.save(IMG_DIR / "v2-interior-err-compare.png", optimize=True)
    in_images.append({
        "id": "wz-img-interior-errors",
        "name": "v2-interior-err-compare.png",
        "caption": "대연회장 실내 정상 출력(왼쪽)과 남쪽 출입구 틈 막힘 오류(오른쪽 빨간 테두리) 나란히 비교.",
        "dataUrl": URL("v2-interior-err-compare.png"),
    })
    in_err_md = "\n".join([
        "# wizarding_world 실내 · 정상/오류 나란히 비교",
        "",
        HEAD,
        "",
        f"왼쪽은 `build_hand_interior_room` 정상 출력(검증 오류 0건)이고, 오른쪽은 남쪽 출입구 틈(`({first_in_err[1]},{first_in_err[2]})`) 위에 막힘 트렁크(`wz-v2-in-steamer-trunk`)를 잘못 얹어 검출된 `{first_in_err[0]}` 오류다 (`v2-interior-err-compare.png`).",
        "- 규칙: 남쪽 출입구 틈과 그 바로 위 2칸은 항상 비워 두며, 벽장·칠판·거울(`snap: \"wall-north\"`)은 북쪽 벽 아래 첫 바닥 줄에만 놓는다.",
    ])

    v2_fl_txt = ", ".join(f"`{k}`({v['ko']})" for k, v in RSPEC["floors"].items() if k.startswith("wz-v3-"))
    v2_wl_txt = ", ".join(f"`{k}`({v['ko']})" for k, v in RSPEC["walls"].items() if k.startswith(("wz-v2-", "wz-v4-")))
    ob_txt = ", ".join(f"`{k}`({v['ko']})" for k, v in RSPEC["objects"].items())
    indoor_md = "\n".join([
        "# wizarding_world · 마법학교·호그스미드 다실 실내 방 짓기 (`build_hand_interior_room`)",
        "",
        HEAD,
        "",
        "- 실내 짓기: `build_hand_interior_room({ tileset: \"wizarding_world\", name, layout: { program: \"wz-great-hall\" } })`.",
        f"- 고유 바닥(`floor`): {v2_fl_txt}.",
        f"- 고유 벽면(`wall`): {v2_wl_txt}.",
        "- 방 구성(`layout.program` 11종): `wz-great-hall`(대연회장·회랑) · `wz-common-room`(기숙사 휴게실·서재) · `wz-dorm`(기숙사 침실·라운지) · `wz-potions`(지하 마법약 교실·시약실) · `wz-library`(도서관 금서구역·천문실) · `wz-greenhouse`(약초학 온실·모종실) · `wz-infirmary`(성채 병동·집무실) · `wz-owlery`(부엉이탑·우편창구) · `wz-honeydukes`(허니듀크 과자점·포장실) · `wz-wandshop`(지팡이·마도서점) · `wz-three-broomsticks`(스리브룸스틱스 주점·응접실).",
        f"- 실내 가구·문(`objects`, {len(RSPEC['objects'])}종): {ob_txt}.",
    ])

    # 4. Characters & Effects categories (preserved!)
    char_lines = [
        "# 인물·생물 걷기 칩",
        "",
        "이벤트 그래픽 `{type:\"bundled\", textureKey:\"tex_oprn_charset_wizarding<시트>\", characterIndex:<칸>}`. 시트는 RM2K3 CharSet 288×256(8명 = 4열×2행, 한 명 3프레임×4방향).",
        "",
        "| id | 이름 | 공간 | 시트 | 칸 | 외형 |",
        "|---|---|---|---|---|---|",
        *[f"| `{ch['id']}` | {ch['name']} | {ch['spaceName']} | Wizarding{ch['sheet']} | {ch['index']} | {ch['desc'][:140]} |" for ch in CHARS["characters"]],
    ]
    char_images = []
    for n in range(1, CHARS["sheets"] + 1):
        im = Image.open(ROOT / f"public/assets/generated/charsets/Wizarding{n}.png").convert("RGBA")
        im2 = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        cname = f"charset-{n}.png"
        im2.save(IMG_DIR / cname, optimize=True)
        char_images.append({
            "id": f"wz-img-charset-{n}",
            "name": f"Wizarding{n}.png",
            "caption": f"Wizarding{n} 시트 2배(nearest). 칸 0~3 윗줄, 4~7 아랫줄.",
            "dataUrl": URL(cname),
        })

    fx_lines = [
        "# 움직이는 칸 (애니메이션)",
        "",
        HEAD,
        "",
        "맵에는 **baseTile 번호만** 칠한다(엔진이 frames 개 연속 칸을 fps 로 돌린다).",
        "",
        "| baseTile | frames | fps | 이름 |",
        "|---|---|---|---|",
        *[f"| {st['baseTile']} | {st['frames']} | {st['fps']} | {DATA['tileMeta'][st['baseTile']]['label']} |" for st in DATA["animationStrips"]],
    ]

    refs = [
        {
            "id": "wz-start",
            "name": "wizarding_world · 마법학교·호그스미드 야외 (순서 · 사전 · 완성 예제 3 · 변조 오류)",
            "description": "호그와트 성채 중정·호그스미드 상점가·퀴디치 경기장·검은호수·금지된숲·온실 구성법, 전체 키트 배열 사전, 원본 해상도 완성 예제와 정상/오류 비교.",
            "documents": [
                {"id": "wz-order", "name": "마법학교 야외 · 배치 순서와 규칙(먼저 읽는다)", "markdown": howto_md},
                {"id": "wz-dict-groups", "name": "마법학교 야외 · 바닥 & 조립 키트 전체 배열 사전", "markdown": "\n".join(dict_lines)},
                *out_example_docs,
                {"id": "wz-outdoor-errors", "name": "마법학교 야외 · 정상/오류 나란히 비교", "markdown": out_err_md},
            ],
            "images": out_images,
        },
        {
            "id": "wz-interior",
            "name": "wizarding_world · 마법학교·호그스미드 다실 실내 (방 짓기 · 완성 예제 2 · 정상/오류 비교)",
            "description": "대연회장·기숙사·지하 마법약 교실·도서관·온실·병동·허니듀크·스리브룸스틱스 다실 실내 방 구성 규칙, 원본 해상도 완성 배열 예제, 정상/오류 비교.",
            "documents": [
                {"id": "wz-interior-howto", "name": "마법학교 실내 · 방 짓기 규칙과 가구 목록", "markdown": indoor_md},
                *in_example_docs,
                {"id": "wz-interior-errors", "name": "마법학교 실내 · 정상/오류 나란히 비교", "markdown": in_err_md},
            ],
            "images": in_images,
        },
        {
            "id": "wz-characters",
            "name": "마법 학교 · 인물·생물 걷기 칩",
            "description": f"캐릭터 그림 Wizarding1~{CHARS['sheets']} 의 {len(CHARS['characters'])}명 명단(시트·칸·외형).",
            "documents": [{"id": "wz-chr-roster", "name": "인물·생물 명단", "markdown": "\n".join(char_lines)}],
            "images": char_images,
        },
        {
            "id": "wz-effects",
            "name": "마법 학교 · 움직이는 칸(애니메이션)",
            "description": f"animationStrips {len(DATA['animationStrips'])}개 — baseTile 부터 가로 연속 프레임.",
            "documents": [{"id": "wz-fx-strips", "name": "움직이는 칸 표", "markdown": "\n".join(fx_lines)}],
            "images": [],
        },
    ]
    OUT.write_text(json.dumps(refs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} (cats={len(refs)}, docs={sum(len(c['documents']) for c in refs)}, images={sum(len(c['images']) for c in refs)})")


if __name__ == "__main__":
    main()
