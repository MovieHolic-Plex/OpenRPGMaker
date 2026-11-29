#!/usr/bin/env python3
"""murim_wuxia 참고문서 굽기 — src/assets/murimWuxiaReferences.json · public/assets/murim-wuxia-references/*.png."""
from __future__ import annotations

import json
import math
import os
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

HEAD = (
    f"tilesetId `murim_wuxia` · 그림 `public/assets/murim-wuxia/murim-wuxia-chipset.png`"
    f"(텍스처 `tex_murim_wuxia`, **{N}칸**, 16px 칸, 시트 {TPR * 16}×{math.ceil(N / TPR) * 16}px, 한 줄 **{TPR}칸**). "
    "계열 `oprn-murim` — 다른 칩셋(조선 `joseon_baram`, 전국·에도 `sengoku_edo`, 버들항)의 칸 번호와 섞지 않는다. "
    "팔레트는 잠긴 `fable-city.json` (Carbon Medium 1-pass), 시점은 3/4 탑뷰."
)


def passable(t: int) -> bool:
    return t < 0 or bool(DATA["passability"][t]["up"])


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
    return f"/assets/murim-wuxia-references/{filename}"


def main() -> None:
    outdoor_kits = [k for k in DATA["structureKits"] if k.get("learnedFrom") == "pack-preset"]
    indoor_kits = [k for k in DATA["structureKits"] if k.get("learnedFrom") == "db-authored"]
    out_url = render_kit_sheet(outdoor_kits, "outdoor-kits.png")
    in_url = render_kit_sheet(indoor_kits, "indoor-kits.png")

    howto_md = "\n".join([
        "# murim_wuxia · 무림 강호 야외 배치 — 순서와 규칙 (먼저 읽는다)",
        "",
        HEAD,
        "",
        "## 야외 구성기 (`compose_murim_wuxia_map`)",
        "- `create_map({ name, tilesetId: \"murim_wuxia\", width: 54, height: 46 })` 후 `compose_murim_wuxia_map({ mapId, style, seed })` 한 번으로 짠다.",
        "- `style`: `sect_mountain`(명문정파 본산) · `jianghu_town`(강호 객잔 거리) · `bamboo_hermitage`(죽림·도화 은거지) · `martial_dojo`(무관·비무대) · `scholar_quarter`(강남 사합원 상점가) · `demon_sanctum`(마교 혈마전 총단).",
        "- 모든 건물은 남향이며 문 칸(`doors`)은 막힘, 바로 아래 접근칸(`access`)은 걸을 수 있는 바닥이다. 실내 이음은 `link_murim_wuxia_interior` 또는 `create_transfer_pair` 를 쓴다.",
        "- 특정 소품을 더 찍을 때만 `stamp_tileset_object({ mapId, objectId: \"mu-...\", referencePurpose: \"mu-outdoor\" })` 를 쓴다.",
    ])

    dict_lines = [
        "# murim_wuxia · 야외 바닥 & 조립 키트 사전",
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

    dict_lines.extend(["", "## 다중 칸 조립 키트 (`stamp_tileset_object`)", "| 키트 id | 이름 | 크기 | 남쪽 문 칸 |", "|---|---|---|---|"])
    for k in outdoor_kits:
        ent = next((p for p in (k.get("parts") or []) if p.get("kind") == "entrance"), None)
        ent_txt = f"dx={ent['dx']}..{ent['dx'] + ent.get('w', 1) - 1}, dy={k['height'] - 1}" if ent else "-"
        dict_lines.append(f"| `{k['id']}` | {k['name']} | {k['width']}×{k['height']} | {ent_txt} |")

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
            "name": "murim_wuxia · 무림 강호 야외 (순서 · 사전 · 키트 시트)",
            "description": "명문정파 본산·강호 객잔 거리·죽림 은거지·무관·강남 사합원·마교 총단을 짓는 법과 바닥·건물·소품 키트 사전.",
            "documents": [
                {"id": "mu-howto", "name": "murim_wuxia 야외 · 배치 순서와 규칙(먼저 읽는다)", "markdown": howto_md},
                {"id": "mu-dictionary", "name": "murim_wuxia 야외 · 바닥 & 조립 키트 사전", "markdown": "\n".join(dict_lines)},
            ],
            "images": [
                {"id": "mu-img-outdoor-kits", "name": "outdoor-kits.png", "caption": "무림 강호 야외 키트 전체 2배율 도감(Carbon Medium 잠금 팔레트).", "dataUrl": out_url},
            ],
        },
        {
            "id": "mu-interior",
            "name": "murim_wuxia · 무림 강호 실내 (방 짓기 사양 · 가구 시트)",
            "description": "객잔·대전·장경각·무관·단약방·사합원 실내 방을 build_hand_interior_room 으로 짓는 바닥·벽면·가구·프로그램 안내.",
            "documents": [
                {"id": "mu-interior-howto", "name": "murim_wuxia 실내 · 방 짓기 규칙과 가구 목록", "markdown": indoor_md},
            ],
            "images": [
                {"id": "mu-img-indoor-kits", "name": "indoor-kits.png", "caption": "무림 강호 실내 가구 키트 2배율 도감(Carbon Medium 잠금 팔레트).", "dataUrl": in_url},
            ],
        },
    ]
    OUT.write_text(json.dumps(refs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} (outdoor={len(outdoor_kits)}, indoor={len(indoor_kits)})")


if __name__ == "__main__":
    main()
