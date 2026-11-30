# sengoku_edo — 전국·에도 일본 칩셋 (손 도트, 2026-10-14)

전국·에도 시대 일본 무대: 성하마을, 여관 거리(역참), 무가 저택과 다실, 천수각과 해자, 신사·절 경내, 논이 있는 농촌, 그리고 다다미 실내.
현대 일본 거리 `jp_city`, 조선 `joseon_baram` 과는 **다른 계열**(`oprn-sengoku`)이다. 칸 번호를 섞지 않는다.
모든 그림은 코드 손 도트다(생성 이미지 없음). 사람·글자·상표·가문 문장은 없다. 사람은 Actor1 캐릭터 이벤트로 둔다.
`.herdr-web-ui/paste-20261013-*.png` 같은 참고 스크린샷은 분위기 참고로만 봤다. 따라 그리거나 커밋하지 않았다.

## 파일 지도

| 무엇 | 어디 |
|---|---|
| 팔레트 잠금·그림 엔진 | `scripts/content/sengoku-edo/art/px.py`(램프 24개, 칸마다 재질+단) · `kit.py` · `arch.py`(지붕·벽·도리이 그리개) |
| 야외 조각 | `art/terrain.py`(바닥·오토타일 43) · `art/buildings.py`(건물 32) · `art/props.py`(소품·나무 47) |
| 실내 | `art/interior.py`(jp-city `ikit` Registry 재사용: 바닥 4 · 벽면 5 · 천장 · 가구 36) |
| 굽기 | `bake_se.py`(lib/se_bake_lib.py = campus theme_bake 사본 + walk·floor·blocked_ground) → `public/assets/sengoku-edo/sengoku-edo-chipset.png`, `src/assets/sengokuEdo{Tileset,Sheet,RoomSpec}.json`, 핀 `tiledata/sengoku-edo/bake-pins.json` |
| 참고문서 | `bake_refs_se.py` → `src/assets/sengokuEdoReferences.json`(그림은 `public/assets/sengoku-edo-references/` 경로만). 용도 `se-outdoor`(howto·사전·예제 4·변조 오류)와 `se-interior` |
| 정의·번들 | `src/project/defaults/sengokuEdo.ts`, `bundled.ts`·`bundledChipsetGeometry.ts`·`defaultAssets.ts ensureBundledTilesets`·`defaultMaps`(바닥 1번 풀밭) |
| 구성기 | `src/project/sengokuEdoComposer.ts`(순수 함수) · 도구 `src/editor/tools/sengokuEdoTools.ts`(`compose_sengoku_edo_map`, `link_sengoku_edo_interior`) |
| 방 견본 | `src/assets/sengokuEdoRoomTemplates.json`(손으로 짠 15방 + 방 구성 7개). `handInterior/templates.ts` 가 공용 견본과 합친다 |
| 조수 연결 | `src/ai/sengokuEdoPolicy.ts` → plainTurn(jp_city 보다 먼저)·executionRoute 노트·systemPrompt 줄 · 월드맵 sengoku 테마 → `THEME_TOWN_TILESETS` |
| QA | `qa/compose-scene.mts`+`render_scene.py`(구성기 → 시트 칸 그림) · `qa/check-sengoku-compose.mts`(도구 그대로, 6 용도×6 씨앗) · `qa/check-sengoku-interiors.mts`(방 구성 7 + 다실) |

재생성은 다음 두 줄이다. 이때 칸 번호는 덧붙이기만 한다.

```
python3 scripts/content/sengoku-edo/bake_se.py
python3 scripts/content/sengoku-edo/bake_refs_se.py
```

## 3/4 관문 (object-gate)

- 모든 조각은 `npm run harness -- object-gate review --batch <jsonl>` 영수증을 받은 화소 해시만 굽는다(`se_bake_lib.gate_status`).
- **판정자 프로필이 보정되지 않았다.** 그래서 지금 «pass» 는 전부 **임시 통과**로 센다. 야외 119와 실내 44다.
- 판정자는 윗면을 수평 띠로만 그린 조각을 「정면 입면도」로 떨어뜨린다. 다시 그린 방법은 다음과 같다.
  - 사다리꼴 윗면(뒤 변이 2~4px 좁다), 깊이 방향 결, 밝은 윗면과 어두운 뒤 테두리를 쓴다.
  - 둥근 부분은 타원 원반(`props.disc`)으로 그린다.
  - 석등·길등은 큰 타원 갓으로 그린다.
- 3~4번 다시 그려도 떨어진 조각은 **굽지 않았다.** 물레방아, 볏덕(하자), 대울타리, 병풍이다. 종류(kind)나 기준은 완화하지 않았다.
  - 바꾼 종류는 하나뿐이다. 차 주전자를 container → round_body 로 바꿨다. 뚜껑 있는 둥근 몸통이라 사실에 맞는 분류다.

## 구성기 규칙 (요약 — 정본은 참고문서 se-howto)

- 물과 논을 먼저 깐다. 그다음 남향 건물 줄, 길(문 접근칸에서 아래로 내려가 옆으로 곧게), 소품(발자국 + 여백 예약), 나무, 가장자리(풀↔흙길, 물가 축대), 바닥 변주 순서다.
- 다리 상판은 위층 O 칸이라 밑의 물 X 를 이긴다(엔진 collision.ts 규칙). 도리이·성문·문루 통로는 ★ 걷는 칸이다.
- 성의 서·동 해자와 성벽은 맵 북쪽 끝까지 닿는다. 북쪽 틈으로 다리를 건너지 않고 성에 들어가는 길을 막기 위해서다.
- 도구는 엔진 통행(BFS)으로 확인한다. 시작 칸에서 모든 문 접근칸에 닿아야 한다.
  - 실패하면 다음 씨앗을 최대 4번까지 본다. 그래도 안 되면 맵을 바꾸지 않는다.
  - 빈 맵이 작으면 그 용도의 기본 크기로 키운다.

## 적대 시각 QA 한 번 + 개선 한 번 (2026-10-14)

QA 대상은 엔진 렌더러 원본 해상도다. 성하마을·성·신사/절·농촌·무가 저택 다섯 장면과 다다미 실내(무가 저택 방 구성)를 봤다. 칸 좌표는 씨앗 0 기준이다.

| # | 결함(상자) | 원인 | 개선 |
|---|---|---|---|
| D1 | 짙은 풀 네모 덩이 | 값 잡음에 문턱 하나만 걸었고, 대비가 큰 칸을 썼다 | 덩이 속만 채우고 가장자리는 확률로 흩뜨림 |
| D2 | 들판에 외톨이 검은 네모 | 숲 덤불 목록에 생울타리 토막(`se-hedge`)이 들어 있었다 | 덤불 목록에서 뺐다 |
| D3 | 배 둘레 회색 축대 테 (15..17,23) | 마감 단계가 배 칸을 뭍으로 보고 물가 칸을 깔았다 | 아래층이 물인 칸은 물로 본다 |
| D5 | 절 경내 빈 자갈 벌판 11×17 | 자갈 정원이 남는 자리를 다 채웠다 | 8×5 이하 `zenGarden`(바위 셋) + 소나무·석등 |
| D6 | 경계 대숲이 한 줄로 늘어섬 | 4칸 간격 직선 | 두세 포기 덩이, 간격·x 흔들기 |
| D7 | 새전함이 풀밭 아무 데나 | 빈 자리 찾기로 놓였다 | 본전 앞마당 돌 위, 참배길 옆 |
| D8 | 벼 사각형에 물 테, 논이 연못처럼 보임 | 논두렁 칸이 물논 그림인데 자란 벼 논에도 둘렀다 | 자란 벼·익은 벼 논은 한 칸으로 채우고 풀 두렁이 경계. 물논 비율을 줄였다 |
| D9 | 집 뒤 나무가 일렬로 등간격 | 고정 간격 줄 | 건너뛰기·덩이·높이 흔들기 |
| D10 | 무가 정원 전체가 빈 자갈판 | D5 와 같다 | 자갈 8×5 + 작은 연못(축대) + 눈 석등·소나무 |
| D11 | 다실 아래 5×10 이끼 판 | 다실 아래 끝까지 이끼로 칠했다 | 다실 앞 3줄만 |
| D12 | 다실 앞 흙길 띠 + 물통 | 이끼가 길망이 아니라서 마지막 connect 가 흙길로 이었다 | 디딤돌 바닥 칸(걷는 stone 쓰임)으로 잇는다. 다실 자리 후보는 세 곳 |

- 실내에는 큰 결함이 없었다. 성 알현실과 도장에서 「ㅁ자 한 방」 경고가 나서, 방 구성에 두 번째 방을 더했다(대기 다다미 방·서재).
- 남은 것(개선하지 않음):
  - 성 세로 성벽(`se-castle-wall-v`)이 1칸 폭이라 가늘게 보인다.
  - 짙은 풀 변주가 아직 칸 단위로 보인다.

## 화풍 2판 — 버들항 결 맞추기 (quality-b, 2026-10-14)

- 바꾼 것(같은 칸 크기·같은 id, 핀은 덧붙이기만 — 기와 변주로 갈라진 칸·넓어진 수관 칸 47개가 새 번호 1014~1060):
  - 나무 6종(벚·단풍·흑송·작은 솔·삼나무·버들)과 철쭉: 수관 하나짜리 막대사탕 → `props.canopy` 잎 덩이 여럿(덩이마다 왼위 빛·아래 테·2px 잎결·하이라이트 점, 구멍 메움 `fill_holes`), 짧은 줄기 + 뿌리 퍼짐(`trunk2`, 윤곽 ki 0단), 풀 위 접지 그늘(`ground_shade`).
  - 풀밭: grass·grass-b 가 바탕 단이 달라 칸마다 섞으면 16px 바둑판이 보였다 → 모두 같은 바탕 단, grass-b 는 반점·풀 포기만 조금 더 짙게. 16 주기 잡음 무늬(같은 하트 모양 반복)를 뺐다.
  - 흙길: 잔돌 5개(큰 돌 2·작은 돌 3, 밝은 윗면·밑 그늘)·팬 자국 2·옅은 얼룩 디더. 해자 물: 줄마다 같은 자리 반짝임(가로 줄무늬) → 아무 자리 잔물결 5개.
  - 기와(`arch._tile_px vary`): 기와 장 단위로 밝거나 바랜 장·반사·덮인 그늘. 담 갓 기와·담 부품은 `vary=False` 로 그대로(조립 영수증 보존).
- 영수증: 바뀐 조각 55개 object-gate 재판정 55 PASS(+grass-b 다시 1) — 프로필 미보정이라 **임시 통과**. FAIL 0.
- 지표(시트, `/tmp/qb/metrics.py`): p90 13→13 · darkV 37→37 · sat 0.389→0.387 — 시트 전체 지표는 거의 안 움직였다(건물·실내 칸이 다수, 윤곽 sumi 를 안 바꿨다). 차이는 장면 눈 비교로 본다.
- 조수(Argon medium, 「전국시대 성하마을 만들어줘」, 실제 입력창): 6.5 → 7.5. 같은 compose 배치에 풀 바둑판이 사라지고 나무 수관이 찼다. 시작 위치도 새 맵 (26,47)로 잡혔다(composerStart). 저장→재로드 일치. 남은 감점은 마치야 두 외형 반복, 해자 밖 빈 풀밭, 실내·NPC 0.
- 남은 이질감: 대숲·실내·건물 윤곽은 여전히 sumi(순흑에 가까움, 바꾸면 영수증 163개 재판정), 버들 가지가 줄처럼 곧다, 기와는 여전히 세로 골이 규칙적, 장면 구성이 성기다(구성기 몫 — 덤불·나무 덩이 밀도가 버들항보다 낮다).

## 직각 지붕 다시 그리기 (2026-11-12, 오너 지시)

오너 2026-11-12: «이 에디터는 시야각이 직교해야하므로 sengoku_edo se-machiya-a 이런 식의 직각 지붕이어야하는데 … Fable 5.2 Medium 으로 1번만 시도». `se-machiya-a` 가 기준이고, 같은 칩셋 안의 사다리꼴(우진각) 지붕 10채를 그 투영으로 맞췄다.

- Claude Fable 5.2 medium 한 방으로 **지붕만** 다시 그렸다(벽·문·기단은 코드 그림 그대로): `se-minka`·`minka-small`·`barn`·`chashitsu`·`chaya-thatch`(이엉) · `se-onsen`·`dojo`·`samurai-house`·`temple-hall`(기와) · `se-shrine`(동판). 지붕 기울기(모델 없음) 11~22px → 0~1px.
- 덮어쓰기: `tiledata/sengoku-edo/fable-roofs/<조각>.png` + `index.json` → `art/kit.py` 의 내보내기가 `scripts/content/lib/fable_roofs.py` 로 코드 그림 위에 덮어 `_gate/se-*.png` 를 쓴다. 코드 그림이 바뀌면 멈춘다.
- 관문: **3/4 관문 미통과 — 오너 면제** 묶음 `fable-redraw-roofs-sengoku-edo-2026-11-12`(bundle·shared, 스토어 제외). `se_bake_lib.gate_status` 가 면제된 그림을 받는다(`WAIVED` 목록). 통과가 아니다.
- 칸 번호(jp_city 와 같은 규칙): **옛 칸은 옛 그림 그대로, 다시 그린 지붕은 시트 끝의 새 칸**(1061 → 1227, 새 칸 166)이고 다시 그린 10채의 키트만 새 칸을 가리킨다. 이미 깔린 맵은 전과 똑같이 보이고 새로 찍는 건물만 새 지붕이다. `se_bake_lib.Outdoor.keep_old_cells(옛 시트)` + `put`: 이미 번호를 받은 자리 키의 그림이 옛 시트의 그 칸과 다르면 옛 칸에 옛 그림을 남기고 `키@r<그림 해시>` 로 새 번호를 받는다(다시 구워도 같은 번호 — 두 번 구워 시트·정의·핀 해시 동일 확인). 검사(모델 없음, `~/z-project/assistant-fable-runs/redraw/roofs/laid_check.py`): 옛 칸 1061개 중 새 시트에서 화소가 달라진 칸 0 · 옛 칸의 통행/우선순위 변화 0 · 옛 키트 28채를 찍은 맵(11×175칸)을 옛 시트/새 시트로 그린 그림의 다른 화소 0.
- **지붕 높이(2026-11-12, 오너 «지붕의 height 그러니까 세로 길이가 너무 길면 또 곤란함»)**: 한도는 `~/z-project/assistant-fable-runs/redraw/CONTRACT.md` §1 «roof height»(지붕 덩이 높이 ≤ 44px · 폭 128px 이상 48px · 덩이 몫 ≤ 55%, 기준 se-machiya-a/b 32px 와 버들항 집). 넘는 8채를 **코드로** 낮췄다(모델 호출 0): 용마루 6줄·처마 6줄을 지키고 지붕 가운데에서 무늬 주기의 배수만큼 줄을 빼 위쪽을 내렸다. `temple-hall` 55 → 35px · `minka` 51 → 28 · `dojo` 48 → 36 · `samurai-house` 46 → 36 · `chaya-thatch` 44 → 24 · `minka-small`·`barn`·`chashitsu` 36 → 26. 벽·문 화소·그림 크기·키트 칸 수·입구는 그대로이고 맨 윗줄 칸 19개(본당 9 · 민가 6 · 찻집 4)가 빈 칸(-1)이 됐다. 덮어쓰는 그림은 같은 `fable-roofs/<조각>.png`, 면제 묶음은 `--replace` 로 다시 적었다. 굽기: 1227 → 1280칸(새 칸 53), 옛 칸 1227개 화소·통행 변화 0, 옛 키트 28채 맵 화소 차이 0. `se_bake_lib.Outdoor.retire_cells`: 번호는 있는데 이번 굽기에서 아무도 안 쓰는 칸(앞서 붙인 높은 지붕의 `…@r<해시>` 칸)도 옛 시트의 그림과 옛 정의를 그대로 지킨다 — 그 칸으로 깔아 둔 맵이 빈 칸이 되지 않는다. 구성기 걷기 검사(village·samurai·temple·castle-town, 같은 씨앗): 걸을 수 있는 칸 1373 → 1391 · 1797 → 1806(빈 칸이 된 자리), 접근칸 전부 도달.
- 남은 것: `se-castle-turret`(2단 지붕 — 상자를 손으로 나눠야 한다), 예외(천수각·탑·종루·문·도리이). 표·전후 그림 http://mdc-server:18301/roof-orthogonal.html

## 조수 v2 의 실내 종류 (2026-11-12)

조수 v2 세계 표(`src/ai/v2/place/world.ts`)가 방 구성 여섯을 실내 종류로 싣는다: `farmhouse`(minka) · `townhouse`(machiya) · `inn`(ryokan-1f) · `samurai-house` · `dojo` · `castle-hall`.
방 구성 도구(`build_hand_interior_room`, `layout:{program, seed}`)로 짓고, 바깥 맵의 그 건물 문(농가 / 마치야·가게·대장간 / 여관·온천 / 무가 저택 / 도장 / 천수각)에 잇는다.
전에는 실내 종류가 0이라 «촌장 집» 같은 실내 요청이 거절됐다. 표·크기·남은 것(여관 2층·다실)은 `openwiki/assistant-v2.md` 「전국·에도 세계의 실내 종류」.
방 구성을 더하거나 이름을 바꾸면(`src/assets/sengokuEdoRoomTemplates.json programs`) 그 표의 `value` 와 `test/aiPfx2.test.ts` (`aiV2SengokuRooms`) 를 같이 고친다.

## 조수 실측

`/tmp/se-gemini/rerun.sh` 는 `/tmp/ai-gemini/rerun.sh` 사본이다. 실제 편집기 입력창 경로로 gemini-3.8-flash(high)를 새 기본 프로젝트에서 돌린다. 세 판 모두 SQLite 에 저장한 뒤 다시 읽었고, 해시가 같았다(reloadEqual true).

점수는 엄격한 0~10 이다. 1차를 돌린 뒤 지침을 한 번 고쳤고(커밋 `e88d336e7`), 2차를 돌렸다. 개선 반복은 한 번만 했다.

| 요청 | 1차 | 2차 | 남은 감점 |
|---|---|---|---|
| 전국시대 성하마을 만들어줘 | 7 | 7 | 집 모양 반복, 풀 변주가 칸 단위, compose 뒤에도 노점·볏단을 3개 덧찍음 |
| 에도 시대 여관 거리 | 6.5 | 6 | resize_map 으로 64×40 을 64×25 로 줄임(「줄이지 말라」 지침 무시), 삼나무가 일렬 |
| 사무라이 저택과 다실 | 6 | 6.5 | 덧찍기·크기 변경은 사라졌다. 두 저택 마당이 좌우 거울, 다실 실내 7×7 이 작다 |

- 지침 개선으로 생긴 효과:
  - 빈 시작 맵에서 계열을 묻지 않는다.
  - floor/wall 빠짐 오류가 0이 됐다.
  - 다실은 se-chashitsu 문에 잇는다.
- 지침으로 막지 못한 것:
  - compose 뒤 덧찍기.
  - 맵 축소.
  - 이 둘은 도구 쪽에서 막아야 한다(남은 일). 예를 들어 compose 한 맵의 resize 축소를 거부하는 식이다.

- **시작 위치 (2026-10-14):** `compose_sengoku_edo_map` 이 시작 맵이 손대지 않은 빈 맵이면 이 맵의 시작 칸을 게임 시작으로 잡는다(`composerStart.ts` 공용, 작가가 정한 시작은 안 덮어쓴다). 모델이 `create_map` 으로 새 맵을 지을 때 빈 시작 맵이 그대로 남던 결함.
