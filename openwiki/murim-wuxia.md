# murim_wuxia — 무림 강호 · 중원 협객 정식 번들 칩셋

- **타일셋 ID / 텍스처 / 계열:** `murim_wuxia` · `tex_murim_wuxia` · `oprn-murim` (접두어 `mu-`, 한 줄 48칸, 16px 격자)
- **굽기 스크립트:** `scripts/content/murim-wuxia/bake_mu.py` → `scripts/content/murim-wuxia/bake_refs_mu.py`
- **산출물:**
  - 시트: `public/assets/murim-wuxia/murim-wuxia-chipset.png`, `src/assets/murimWuxiaSheet.json`
  - 정의: `src/assets/murimWuxiaTileset.json`, `src/project/defaults/murimWuxia.ts`
  - 실내 방 사양 & 견본: `src/assets/murimWuxiaRoomSpec.json`, `src/assets/murimWuxiaRoomTemplates.json`
  - 참고문서: `src/assets/murimWuxiaReferences.json`, `public/assets/murim-wuxia-references/*.png`
- **제작 파이프라인:** `object-gen-v2` Carbon Medium (`gemini-4-carbon`, `thought_level: "medium"`) 잠금 팔레트 `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`, `av=0`, `#000000=0px`), `tiledata/murim-ogv2-bundle/` (60종) + `tiledata/murim-ogv2-p5/` (12종) + `tiledata/murim-ogv2/` (6종) 통합. 번들 굽기 출구는 오너 면제(`harness-data/object-gate/waivers/owner-ogv2-murim-bundle-2026-11-29.json`, «3/4 관문 미통과 — 오너 면제»).
- **야외 구성기 & 조수 v2 세계:** `src/project/murimWuxiaComposer.ts` (`compose_murim_wuxia_map`: `sect_mountain` · `jianghu_town` · `bamboo_hermitage` · `martial_dojo` · `scholar_quarter` · `demon_sanctum`), `src/editor/tools/murimWuxiaTools.ts`, `src/ai/murimWuxiaPolicy.ts`, `src/ai/v2/place/world.ts` (`WORLDS` 등록).
