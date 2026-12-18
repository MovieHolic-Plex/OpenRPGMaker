---
name: opening-sequence-directing
description: Use when authoring or reviewing openings, title art, CG, animatics, storybooks, or stage openings in OPRN. 오프닝·타이틀·시네마틱·애니메틱·그림책·무대 오프닝 연출·검수 시.
---

# 오프닝 시퀀스 연출

반복 결함(그림 보행·64색 열화·끊기는 BGM·사분면 배경·소프트락·이중 발동) 방지(`read_assistant_skill({id:"opening-sequence-directing"})`).

## 1. 경로 선택 (6대 연출 패러다임 — 작품마다 다른 호흡·기법을 능동 선택)

한 가지 기본 패턴(`key-cg → title-card` 반복이나 서양풍 `hd2d-diorama` 일변도)에 갇히지 않는다. `get_opening`·`get_title_screen`·`list_opening_media` 확인 후 **`recommend_opening_engine({genre, setting, mood, stylePreference?})`** 가 제시하는 `approaches`(3~4가지 대안 방식)를 비교해 이 작품의 시대·공간·초반 훅에 가장 어울리는 패러다임을 고른다(`compose_3d_opening`·`compose_opening`·`author_opening_stage`·`make_opening_storybook` 선언형 도구는 `plan_opening` 없이 1회 호출로 조립 가능).

- **3D / 2.5D 프로 오프닝 (`compose_3d_opening`):** 선언형 JSON 1회 호출로 WebGL 프로 오프닝을 조립하고 `preview_opening_animatic`으로 2~3시각 검수한다(실제 게임 맵 보행이 필요하면 `author_opening_stage`와 결합).
  1. **`hd2d-diorama` (HD-2D 디오라마 Pro — 정통 JRPG·판타지·마을/항구 기본 추천):** 실제 OPRN 건물(`church-native`·`brick-native`·`cream-native`·`ochre-native`·`cabin-native`)·나무(`tree-oak`·`birch_tree`)·소품(`bell_post_harbor`·`cart_with_hay` 등)·`FantasyPeople` 배우(`hero_boy`·`hero_girl`·`knight`·`mage` 등) + 페더링 자갈길 + 프레넬 수면 반사 + 실시간 새벽→골든아워 일출 + 원형 보케 DoF.
  2. **`ps1-retro-3d` (PS1/PSX 레트로 3D Pro — 사이버펑크·SF 느와르·호러·메카):** 진정 Affine UV + Per-Vertex Gouraud + 정수 버텍스 스냅 + 5-bit Bayer(320×180). 모듈: `cyber-tower`·`neon-sign`·`monorail-viaduct`·`monolith-spire`·`hover-drone`·`orbital-planet`.
  3. **`pixelated-3d` (RenderPixelatedPass 3D Pro — 오픈월드 모험·해양/군도·젤다/포켓몬류):** 320×180 RenderPixelatedPass + 카메라 텍셀 스냅 + 프레넬 등대 광선. 모듈: `cliff-island`·`lighthouse`·`cottage`·`stone-ruins`·`pine-grove`·`wooden-pier`·`sailboat`·`sky-airship`·`sky-lanterns`.
  4. **`voxel-baked-ao` (Ultra-HD 마이크로 복셀 Pro v2 — 동화·부유섬·신사·SRPG):** 체적 8배 밀도 + 면별 베벨 하이라이트 + 4단계 Baked Corner AO + 1.5× SSAA + 4K 그림자. 모듈: `sky-island`·`river-waterfall`·`citadel-keep`·`torii-shrine`·`timber-forge`·`windmill`·`cherry-blossom`·`autumn-maple`·`emerald-pine`·`lantern-post`·`voxel-airship`.
  5. **`depth-mesh-25d` (클린 도트 CG + 3D 깊이 메쉬):** 생성 CG `resourceId`(+선택 `depthResourceId`)를 3D 변위 메쉬·셔터 와이프·비·에디토리얼 챕터 콜아웃·금박 타이틀로 연출.
- **인게임 무대 (`author_opening_stage`):** 인물 보행·대사 **기본**. 앞 `scenes` 직후 `mapId` 1회 재생, 끝(스킵 포함)에 `startMapId`·`startPos` 이동.
- **시네마틱 (`compose_opening`):** **전 해상도 자동 맞춤**(`project.system.playResolution` — 4:3 `320×240`·`640×480`·`1024×768`, 16:9 `480×270`·`1280×720`·`1920×1080`, 세로·정사각, 또는 `width`/`height`/`pixelGrid` 직접 지정) 1회 조립(`vignette`·`grain`·`bpm`·`motion`·`fx`·`sfx`·`captions`·`transition`).
  - **자유 창작 우선 (`template:"custom"` + `layers[]`):** 고정 템플릿에 종속되지 말고 게임 고유 메타포를 백지 무대에 직접 작곡한다. 생성 CG + `clip`(다각형·사각 분할 마스크) + `path`(점진 선화·균열·궤적·마법진 `drawMs`/`smooth`/`dash`) + `boil`(손그림 떨림) + `outline`(스티커 외곽선) + `back-out` 탄성 키 + `ground`(Mode-7 7종) + `paper`(질감 9종) + `scanlines` + `typography.style`(`cinematic|ink|neon`)를 자유 조합.
  - **하이브리드 리믹스 (`extraLayers[]` · `labels[]` · `paper`/`ground`/`scanlines`/`camera` 오버라이드):** 아래 60종은 의무 메뉴가 아니라 **영감 서재·빠른 시작 블록**이다. 어떤 템플릿이든 `labels[]`로 게임 고유 헤드라인·카메라명·문구를 주입하고 `extraLayers[]`·재질 오버라이드로 독창적으로 변형한다.
  - 이미지 기반: `key-cg`(Ken Burns) · `diorama`(2.5D 원경/중경실루엣/전경 시차) · `before-after`(동일 구도 평온→사건 크로스모프+플래시/흔들림) · `living-still`(시네마그래프: `livingRegion`+`glowSpot`)
  - 애니메이틱·엔진: `split-panels`(BPM 사선 만화 컷 2~4분할) · `kinetic-beat`(0.8~2.6초 비트 컷 타이포+실루엣) · `map-tour`(`matchCut:true`로 `author_opening_stage` 직결) · `title-card` · 자연 파노라마(`day-sky`~`sea`)
  - 2D 명작 영감 60종 카탈로그(`compose_opening` template — 자유 변형 가능):
    - **시네마틱/공간(10):** `diorama` · `before-after` · `living-still` · `map-tour`(`matchCut:true`) · `long-march` · `clockwork-gears` · `vertical-ascent` · `underwater-descent` · `train-window` · `campfire-cosmos`
    - **신화/예술/동양화(10):** `tactical-map` · `stained-glass` · `shadow-puppet` · `sumi-ink-scroll` · `tarot-spread` · `constellation-draw` · `woodcut-fable` · `mosaic-tiles` · `ukiyo-waves` · `alchemy-circle`
    - **그래픽/애니OP/팝(10):** `split-panels` · `kinetic-beat` · `popup-collage` · `saul-bass-noir` · `newspaper-montage` · `polaroid-memory` · `film-strip-reel` · `duotone-clash` · `wanted-bounty` · `neon-billboard`
    - **다이아제틱/SF/기기(10):** `crt-terminal` · `blueprint-spec` · `radar-sonar` · `cctv-quad` · `cassette-deck` · `warp-starfield` · `rpg-boot-1bit` · `handheld-boot` · `glitch-corrupt` · `satellite-zoom`
    - **호러/심리/추리(10):** `sketchbook` · `poem-drop` · `venetian-noir` · `evidence-board` · `heartbeat-ecg` · `flashlight-cone` · `eye-awakening` · `broken-mirror` · `blood-moon-eclipse` · `rainy-window`
    - **모험/감성/액션/무대(10):** `blossom-breeze` · `stage-curtain` · `horizon-highway` · `ocean-voyage` · `season-cycle` · `sword-slash-reveal` · `party-lineup` · `comic-impact` · `storybook-turn` · `lantern-festival`
- **장르별 5대 아키타입:**
  - **담백한 서정·에디토리얼 OP (다국어 대응 · 애니/감성/동화/드라마 기본 추천):**
    - `letterbox: 0` (하단 검은 띠·굵은 자막 막대 금지), `transition: "fade"` (수채화·셀화 위 `dither`·`shaft` 금지), `fx: []` 또는 절제된 먼지/꽃잎만.
    - **그림 화풍 (`generate_opening_image`):** `aesthetic: "matte-anime-watercolor"` + `castBible` (인물 머리·안경·복장·체격·자연스러운 목/어깨 자세 불변 규칙). HDR 블룸·렌즈플레어·빛기둥·네온 은하·과밀 배경 금지, 여백 55%+ 확보.
    - **시선 집중 카메라 (`cameraFocus`):** 맹목적 중앙 줌 대신 `{from:{x,y,zoom}, to:{x,y,zoom}}` (정규화 `0..1`, 자동 경계 클램프로 검은 테두리 0px 보장)로 사물→인물·하늘의 대상(새 떼·왕도 등)으로 시선을 이끈다.
    - **여백 다국어 에디토리얼 타이포 (`editorialText`):** `writingMode: "auto"` (한·일·중 CJK는 자동으로 우→좌 세로쓰기 명조체, 영어·유럽어 등 라틴/기타 문자는 자동으로 가로 에디토리얼 세리프), `reveal: "glyph-fade"` (한 글자씩 잔잔한 투명도+미세 부유 등장), `tone: "ink"`(밝은 수채 하늘) 또는 `"ivory"`(황혼·밤). 중간에 글자 없는 **무언(沈黙)의 호흡 컷** 1개 이상 배치. `anchor`는 `cameraFocus` 시작→끝 전 구간에서 인물 얼굴·투구·우상단 스킵 버튼(`Esc · 탭 건너뛰기`)을 가리지 않는 열린 하늘/여백(예: 우측 `{x:0.86..0.91, y:0.20..0.24}`)에 두고, `preview_opening_animatic`으로 초반·중반·후반 프레임을 육안 확인해 겹침이 보이면 즉시 옮기고 `backdrop:"wash"`를 보탠다.
    - **선택적 가독성 바탕 (`backdrop` — 필수 아님, 복잡 배경 시 고려):** 열린 하늘·단색 여백에선 기본값 `"none"`(생략)을 유지해 그림을 살리되, `preview_opening_animatic` 검수 시 창틀·나뭇잎·벽돌·군중처럼 디테일이 복잡한 배경 위에 글자가 얹혀 가독성이 떨어질 때만 선택적으로 `backdrop`을 고려한다 — **`"wash"`**(가장자리 경계 없이 글자 흐름을 따라 점진적으로 번지는 수채 안개), **`"paper-strip"`**(상·하단 페더링 + 가는 양측 금선이 글자보다 반 박자 앞서 스르륵 펼쳐지는 반투명 화지 띠), **`"frosted-pill"`**(은은하게 떠오르는 반투명 둥근 판). 세부 6종 제어 가능: `backdropColor`(`#RRGGBB`), `backdropOpacity`(`0..1`), `backdropRevealMs`(`80..6000`ms, 생략 시 글자 등장 속도에 자동 연동), `backdropFeather`(`0..1`, `0`=선명·`0.5`=기본 화지 페더링·`1`=넓은 안개 번짐), `backdropPadding`(`0.4..2.0`, 여백·띠 폭 배율). 타이틀에도 `titleBackdrop`·`titleBackdropColor`·`titleBackdropOpacity`·`titleBackdropRevealMs`·`titleBackdropFeather`·`titleBackdropPadding` 동일 적용 가능.
    - **타이틀 컷 (`titleStyle: "airy-serif"`):** 어두운 검은 띠(`title-scrim`) 없이 열린 하늘 여백에 명조 글자 페이드 + 가는 금선·마름모 + `titleEn` + `subtitle`.
    - **스포일러 절제 & BGM:** 1화/도입 오프닝엔 후반 비극·반전 스포일러를 넣지 말고(주제와 여운만 암시), `recommend_bgm`으로 281곡 CC0 카탈로그에서 정서에 맞는 어쿠스틱·오케스트라 곡을 골라 단일 재생.
  - 서사 시네마틱(JRPG·판타지): `diorama` → `before-after` → `title-card` → `author_opening_stage`
  - 스타일리시 몽타주(현대·추리·액션): `kinetic-beat` → `split-panels`(흉상) → `title-card` → `map-tour`(`matchCut:true`)
  - 리빙 일러스트(연애·감성·동화): `living-still` ×2 → `map-tour` → `author_opening_stage`
  - 순수 엔진 무대(레트로·CG 없음): `kinetic-beat` → `map-tour`(`matchCut:true`) → `author_opening_stage`
- **저수준 애니메틱 (`create_opening_animatic_shot`):** `set_opening_sprite_states`·`set_opening_region_loop`·`upsert_opening_light_fx`·`upsert_opening_layer`·`animate_opening_layer`, `track:"title-intro"`, 레트로(`384×216`+`set_opening_pixel_grid`).
- **그림책·정지·끄기 (`make_opening_storybook`·`set_opening`·`edit_opening`):** Enter 서사(4~8장, `progression:"confirm"`), `text`·`image`·`video`, `{enabled:false,scenes:[]}`.
- **미제작 간이 알람 (`projectEssentialsAlert`):** 맵·이벤트가 갖춰진 프로젝트에 오프닝(`scenes`·`stage`·`titleIntro`)이 비어 있고 `enabled:false`가 아니면 에디터 우하단 필수 구성 토스트가 사용자에게 오프닝 생성을 알린다. 오프닝 없는 게임이 의도라면 `set_opening({enabled:false,scenes:[]})`로 명시 비활성화해 알림을 깔끔히 끈다.
- **타이틀 (`generate_title_art`+`set_title_screen`):** 키아트(`preset`·`prompt`)+`logoStyle`·`transition`·효과. 고급 판타지·JRPG 톤에는 `uiLook:"gilded"`(`logoStyle:"gold"`·`menuStyle:"plain"`·`logoReveal:"bloom"`·`logoShine:"loop"`) + 영역 효과(`godRays`·`glow`·`motes`·`glint`·`camera`)를 조합하고, 자연 완료와 `Esc` 스킵 양쪽 모두 시작 맵으로 깨끗이 인계되는지 확인한다.
- **하이브리드:** CG·로고 2~3컷 `compose_opening`+보행 `author_opening_stage`(`stage` 보존).

## 2. 절대 금지 — 그림 레이어 보행 (`opening-picture-walkers`)

- `scenes`에서 `sheet`·`walk` 레이어가 `keys.x`·`keys.y`로 이동하면(`place_opening_charset_actor` 이동, `apply_opening_walk`) `review_opening`·`run_lint`가 `opening-picture-walkers`를 낸다.
- **걷는 인물은 `place_npc`(`upsert_event`) 후 `author_opening_stage`(`moveActor`·`approach`·`enterVia`·`exitVia`)로 걷게 한다.** `scenes`엔 흉상·CG·하늘·스트립·로고만 둔다(`author_pixel_art` 막대인간·시트 배경 금지).

## 3. 연속성 — `referenceResourceId`·단일 BGM·전환·자막

1. **도트 조화 기본 · 바이블 · `referenceResourceId`:** 사용자가 수채화·유화·애니 셀·수묵·실사 등 다른 화풍을 명시하지 않으면 `generate_art`·`generate_opening_image`·`generate_title_art`는 **인게임 도트 맵·스프라이트와 어우러지는 16/32비트 도트 일러스트(`pixel art`, `style` 생략 또는 장르별 도트 화풍)** 를 기본으로 생성한다. `plan_opening`에 `bible`(기법 `artStyle`)·`angle`(절반 초과 중복 금지). `generate_opening_image`(핵심 `candidates:3`, 배경 `role:"backdrop"`+`cast:"nobody"`, 전경 `role:"foreground"`)는 `show_opening_image` 후 `referenceResourceId`(`referenceResourceIds` ≤2)로 연결.
2. **단일 BGM:** `recommend_bgm` 또는 `get_soundtrack`→`generate_original_bgm`(`score.loop:true`) 곡을 `musicResourceId`·`configure_opening_music`에 **1회만** 걸어 유지. 효과음만 `sfx`·`upsert_opening_audio_cue`(+`generate_original_se`)로 `atMs` 배치.
3. **전환:** 도입·여운 `fade`(550ms), 전진 ≥2곳 `dither`(600~650ms), 절정·로고 `flash`(240~280ms, `#fff6d8`) ≥3종 혼합(`set_opening_transition`).
4. **자막·시간:** 큐당 1줄(≤30자), `durationMs`(6,000~9,500ms) ≥ `1000+(글자수/6)×1000`ms. `set_opening_caption`은 `letterbox`(`0.12`~`0.15`) 안 `#fff0dc`(대비 ≥4.5:1), 색 전환 ≤2회(384×216 `fontSize` 10~12, `presentation.text.size` 10~13·제목 ≤16). **`author_opening_stage`에 `say`가 있으면 `letterbox` 금지**(`scene-letterbox-dialogue`).

## 4. 시작 맵 클린 인계

- `startMapId` 존재·`startPos` 통행 필수(`start-position` 0). 로고 뒤 여분 샷 금지, 부팅 인트로는 `track:"title-intro"`(`configure_title_intro`·`configure_opening_entry`).
- **`author_opening_stage` 안전망:** 주인공 숨김(`alpha:0`), 타 `auto`·`parallel` 정지(**이중 발동 차단**), 스킵 시 플래그 해제+`look` `reset:true`+`startMapId`·`startPos` `transfer`, 잔여 명령 제거(`scene-commands-after-transfer` 0) 자동 보장.
- **수동 `script_cutscene`·`script_cutscene_staged`:** `trigger:"auto"`, `once:true`, 끝 `fade` `direction:"in"`+`{kind:"camera",mode:"return"}`. `fadeOut` 뒤 `transfer`는 `fade:"none"`, 암전 중 `tint` 금지(`scene-tint-clears-fade` 0), 도착 맵 `trigger:"auto"` 필수.

## 5. 실전 레시피

### 레시피 A — CG + 무대

```ts
plan_opening({intent:"출항",entry:"부두",bible:{premise:"종이 항로 개방",question:"누가?",motifs:["종"],palette:"#0d1b2a,#f4b860",artStyle:"2D cel art",voice:"단문"},shots:[{event:"종탑",composition:"근접",continuity:"새벽",angle:"close-up"},{event:"로고",composition:"전경",continuity:"여명",angle:"wide"}]})
recommend_bgm({scene:"title",query:"새벽 피아노",limit:5})
generate_opening_image({prompt:"Bell in fog",shot:"close-up",role:"backdrop",cast:"nobody",referenceResourceId:"os_1",candidates:2})
show_opening_image({resourceId:"os_2"})
compose_opening({bpm:80,musicResourceId:"bgm_1",shots:[{id:"s1",template:"key-cg",resourceId:"os_2",motion:"zoom-in",sfx:"bell",transition:"dither",captions:["종이 울렸다."]},{id:"s2",template:"title-card",mood:"dusk",sfx:"gong",transition:"flash",title:"안개항"}]})
place_npc({mapId:"m1",id:"e1",name:"지기",x:10,y:12,movement:"fixed",pages:[{lines:["온다."]}]})
author_opening_stage({mapId:"m1",eventId:"ev_s",beats:[{kind:"weather",weather:"fog",intensity:0.4},{kind:"moveActor",eventId:"e1",moves:[{kind:"move",dir:"right"},{kind:"turn",dir:"down"}],wait:true},{kind:"say",context:"narration",text:"닿았다."}]})
preview_cutscene({mapId:"m1",eventId:"ev_s"})
review_opening({})
```

### 레시피 B — 타이틀 + 원곡 + 애니메틱

```ts
generate_original_bgm({name:"맥동",brief:"종과 현악",score:{tempo:72,bars:8,loop:true,tracks:[{instrument:"bell",gain:0.65,pan:0,notes:[{pitch:69,beat:0,duration:4,velocity:0.7},{pitch:72,beat:4,duration:4,velocity:0.65},{pitch:76,beat:8,duration:4,velocity:0.72},{pitch:74,beat:12,duration:4,velocity:0.65},{pitch:69,beat:16,duration:4,velocity:0.7},{pitch:67,beat:20,duration:4,velocity:0.65},{pitch:71,beat:24,duration:4,velocity:0.7},{pitch:69,beat:28,duration:4,velocity:0.68}]}]}})
generate_title_art({preset:"crystalCave",prompt:"Crystal lake",title:"파수꾼",artStyle:"16-bit pixel art",candidates:2})
set_title_screen({musicResourceId:"bgm_1",logoStyle:"glow",transition:{kind:"flash",durationMs:600}})
create_opening_animatic_shot({shotId:"c1",durationMs:7500,width:384,height:216})
set_opening_pixel_grid({shotId:"c1",width:384,height:216})
place_opening_background({shotId:"c1",layerId:"bg",resourceId:"os_1"})
upsert_opening_layer({shotId:"c1",layer:{id:"fg",kind:"image",role:"foreground",resourceId:"os_2",anchorX:0,anchorY:0,x:0,y:0,width:384,height:216,opacity:0,keys:{opacity:[{atMs:0,value:0},{atMs:5000,value:1}]}}})
set_opening_region_loop({shotId:"c1",layerId:"bg",region:{x:172,y:96,width:40,height:32,mode:"palette-cycle",colors:["#5cb8ff","#ffffff"]}})
upsert_opening_light_fx({shotId:"c1",layerId:"b",kind:"shaft",x:140,y:16,width:64,height:152,pulse:{hz:0.6,amount:0.25,pattern:"pulse",seed:3}})
animate_opening_camera({shotId:"c1",camera:{x:192,y:100,zoom:1,keys:{y:[{atMs:0,value:100},{atMs:7500,value:114}]}}})
set_opening_caption({shotId:"c1",layerId:"cap",cues:[{atMs:500,text:"봉인이 뛰었다."}]})
set_opening_transition({shotId:"c1",transition:{kind:"dither",durationMs:650}})
configure_opening_music({musicResourceId:"bgm_1"})
preview_opening_animatic({shotId:"c1",atMs:[0,3500,7000]})
```

### 레시피 C — 담백한 서정·에디토리얼 OP (한·일·영 다국어 대응)

```ts
generate_opening_image({
  prompt: "Quiet morning bridge with small distant white doves flying toward a hazy capital dome on the horizon",
  shot: "wide", aesthetic: "matte-anime-watercolor",
  castBible: "Keep exact hair, glasses, outfit, and natural front-facing neck/shoulder anatomy across shots",
  captionSide: "right",
})
compose_opening({
  width: 1280, height: 720, letterbox: 0, vignette: 0.04, bpm: 72,
  musicResourceId: "cc0-bgm-rtp-alg-001",
  shots: [
    {
      id: "s1", template: "key-cg", resourceId: "os_1", durationMs: 6500, transition: "fade",
      cameraFocus: { from: { x: 0.25, y: 0.56, zoom: 1.24 }, to: { x: 0.72, y: 0.44, zoom: 1.06 } },
      editorialText: { lines: ["「열 해의 여정이」", "「끝난 아침」"], writingMode: "auto", font: "serif", tone: "ink", anchor: { x: 0.90, y: 0.14 }, reveal: "glyph-fade" },
    },
    // 무언의 호흡 컷 (글자 없음 — 그림과 음악으로 여운)
    { id: "s2", template: "key-cg", resourceId: "os_2", durationMs: 5500, transition: "fade", cameraFocus: { from: { x: 0.36, y: 0.68, zoom: 1.22 }, to: { x: 0.62, y: 0.34, zoom: 1.05 } } },
    // 타이틀 컷 (어두운 scrim 없이 하늘 여백 명조 + 금선)
    {
      id: "s3", template: "title-card", resourceId: "os_3", durationMs: 7500, transition: "fade",
      cameraFocus: { from: { x: 0.50, y: 0.56, zoom: 1.09 }, to: { x: 0.50, y: 0.46, zoom: 1.03 } },
      title: "장송의 프리렌", titleEn: "F R I E R E N", subtitle: "제1화 · 모험의 끝",
      titleStyle: "airy-serif", titleTone: "ink", titleY: 0.28,
    },
  ],
})
// 다국어 영문 예시: writingMode:"auto" 가 자동으로 가로 에디토리얼 세리프로 전환
// editorialText: { lines: ["When the sea forgot its name,", "one lantern stayed lit."], writingMode: "auto", tone: "ivory", anchor: { x: 0.50, y: 0.16 } }
preview_opening_animatic({ shotId: "s1", atMs: [1200, 3800, 5800] })
```

## 6. 하지 말 것

- **그림 보행(`opening-picture-walkers`)·배경 `(0,0)` 금지:** 보행은 `author_opening_stage`, 배경은 `place_opening_background`.
- **전체 배경 스크롤·소수 줌·일반 CG `pixelGrid` 금지:** `scroll-x`/`scroll-y`는 하늘 띠만, 격자 `zoom`은 `1`·`2`, 일반 CG는 `compose_opening`.
- **배경 중복·`titleGraphic` 오용·로고 겹침 금지:** 재사용·`titleGraphic` 배경 금지, 소품(`y:16..44`)·제목(`y:82..135`) 분리.

## 7. 완료 전 확인

- [ ] `show_opening_image`·`show_title_opening` 확인 및 `preview_opening_animatic` **≥25% 간격 2시각+** 검수(`inspect_opening_timeline`은 구조만)?
- [ ] `author_opening_stage`·`script_cutscene` 후 `preview_cutscene` 호출?
- [ ] `review_opening`(`warnings`·`styleLock.issueCount` 0) 및 `run_lint`(`opening-picture-walkers`·`start-position`·`scene-letterbox-dialogue`·`scene-commands-after-transfer`·`scene-tint-clears-fade`·`audio-unplayable` 0) 통과?
