---
name: opening-sequence-directing
description: Use when authoring or reviewing openings, title art, CG, animatics, storybooks, or stage openings in OPRN. 오프닝·타이틀·시네마틱·애니메틱·그림책·무대 오프닝 연출·검수 시.
---

# 오프닝 시퀀스 연출

반복 결함(그림 보행·64색 열화·끊기는 BGM·사분면 배경·소프트락·이중 발동) 방지(`read_assistant_skill({id:"opening-sequence-directing"})`).

## 1. 경로 선택 (5대 핵심 엔진 × 14종 2D 양식 × 60기법)

`get_opening`·`get_title_screen`·`list_opening_media` 확인 후 **`recommend_opening_engine({genre, setting, mood, stylePreference?})`** 로 게임 장르에 맞는 핵심 오프닝 엔진을 먼저 고르고 `plan_opening` 설계(`get_opening_direction`·`get_animatic_capabilities`·`get_opening_references`, 계획 `shots` 수=`scenes` 수).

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
- **장르별 4대 아키타입:**
  - 서사 시네마틱(JRPG·판타지): `diorama` → `before-after` → `title-card` → `author_opening_stage`
  - 스타일리시 몽타주(현대·추리·액션): `kinetic-beat` → `split-panels`(흉상) → `title-card` → `map-tour`(`matchCut:true`)
  - 리빙 일러스트(연애·감성·동화): `living-still` ×2 → `map-tour` → `author_opening_stage`
  - 순수 엔진 무대(레트로·CG 없음): `kinetic-beat` → `map-tour`(`matchCut:true`) → `author_opening_stage`
- **저수준 애니메틱 (`create_opening_animatic_shot`):** `set_opening_sprite_states`·`set_opening_region_loop`·`upsert_opening_light_fx`·`upsert_opening_layer`·`animate_opening_layer`, `track:"title-intro"`, 레트로(`384×216`+`set_opening_pixel_grid`).
- **그림책·정지·끄기 (`make_opening_storybook`·`set_opening`·`edit_opening`):** Enter 서사(4~8장, `progression:"confirm"`), `text`·`image`·`video`, `{enabled:false,scenes:[]}`.
- **타이틀 (`generate_title_art`+`set_title_screen`):** 키아트(`preset`·`prompt`)+`logoStyle`·`transition`·효과.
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

## 6. 하지 말 것

- **그림 보행(`opening-picture-walkers`)·배경 `(0,0)` 금지:** 보행은 `author_opening_stage`, 배경은 `place_opening_background`.
- **전체 배경 스크롤·소수 줌·일반 CG `pixelGrid` 금지:** `scroll-x`/`scroll-y`는 하늘 띠만, 격자 `zoom`은 `1`·`2`, 일반 CG는 `compose_opening`.
- **배경 중복·`titleGraphic` 오용·로고 겹침 금지:** 재사용·`titleGraphic` 배경 금지, 소품(`y:16..44`)·제목(`y:82..135`) 분리.

## 7. 완료 전 확인

- [ ] `show_opening_image`·`show_title_opening` 확인 및 `preview_opening_animatic` **≥25% 간격 2시각+** 검수(`inspect_opening_timeline`은 구조만)?
- [ ] `author_opening_stage`·`script_cutscene` 후 `preview_cutscene` 호출?
- [ ] `review_opening`(`warnings`·`styleLock.issueCount` 0) 및 `run_lint`(`opening-picture-walkers`·`start-position`·`scene-letterbox-dialogue`·`scene-commands-after-transfer`·`scene-tint-clears-fade`·`audio-unplayable` 0) 통과?
