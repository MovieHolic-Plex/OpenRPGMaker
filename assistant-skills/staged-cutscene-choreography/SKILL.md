---
name: staged-cutscene-choreography
description: Use when directing picture-layer action cutscenes in OPRN Studio with script_cutscene_staged and generate_cutscene_art — truck/vehicle collisions (isekai opening), monster/boss charges, chases, screen crossings, smash terrain breaks, flashback illustrations, or in-game monochrome flashback map round-trips. 트럭 충돌(이세계 전생)·탈것 돌진·괴수 난입·추격 횡단·지형 파괴·회상 일러스트·대화 중 인게임 흑백 회상 맵 왕복 연출을 자연스러운 타이밍과 타격감으로 연출할 때.
---

# 무대 컷신 연출 (staged cutscene choreography)

맵 타일·1칸 NPC 이동만으로 보여 줄 수 없는 큰 동작(트럭 충돌, 괴수 횡단, 대형 병기 파괴, 회상 일러스트)을 `script_cutscene_staged` + `generate_cutscene_art` + `preview_cutscene` 으로 자연스럽게 연출하는 지침이다.

원본: 저장소 `assistant-skills/staged-cutscene-choreography/SKILL.md`. 편집기 조수는 `read_assistant_skill({id:"staged-cutscene-choreography"})` 로 읽는다.

## 1. 언제 쓰고, 언제 안 쓰나

- **이 스킬을 쓴다 (`script_cutscene_staged`)**:
  - 트럭·차량·열차가 화면을 달려와 인물을 들이받는 충돌 장면
  - 대형 몬스터·괴수·기계가 화면을 가로질러 돌진하거나 맵 타일을 부수는 장면(`smash`)
  - 빈 무대 배경 그림(`role:"backdrop"`) 위에 캐릭터셋 인물과 소품을 올려 연출하는 장면
  - 회상·환영·꿈처럼 일러스트(`style:"illustration"`)가 화면을 덮는 장면, 또는 대화 도중 별도 흑백 회상 맵으로 왕복 전이해 다인 연기를 보여 주는 장면(아래 레시피 C)
- **이 스킬을 안 쓴다**:
  - 일반 맵 위 대화·NPC 출입·카메라 팬 → `script_cutscene` + `game-scene-polish` 스킬
  - 게임 시작 오프닝 시퀀스(`system.opening`) → `opening-sequence-directing` 스킬
  - `script_cutscene` 의 raw `picture move` 로 픽셀 좌표를 손으로 계산하지 않는다(엔진이 거부한다 — 항상 `script_cutscene_staged` 사용).

## 2. 소재 선택 순서 (새로 그리기 전에 있는 것부터)

1. **사람(주인공·NPC)**: `generate_cutscene_art` 로 그리지 않는다. 게임 캐릭터셋을 `actors[].character:{resourceId, characterIndex}` 로 두고, 주인공이면 `hero:true` 를 붙여 컷신 속 인물과 맵 위 주인공 그래픽을 자동으로 일치시킨다.
   - 일반 판타지·현대: `tex_easyrpg_charset_actor1`~`4` (번호 `0`~`7`)
   - 몬스터 수집 등 장르 잠금 프로젝트: 허용된 칩(예: `tex_scarloxy_charset_people1`)만 사용.
2. **몬스터·동물**: 새로 생성하지 않고 `list_monster_resources` 로 게임에 이미 있는 도트(`scarloxy-monster-*` 등)를 `actors[].resourceId` 로 그대로 쓴다.
3. **공격·폭발 이펙트**: 그림을 생성하지 않고 `get_database_records({collection:"battleAnimations"})` 의 id 를 `animate` 단계로 재생한다.
4. **효과음·BGM**: `list_resources({kind:"se"})` · `recommend_bgm` 으로 고른 실제 리소스 id 를 `se` / `bgm` 단계에 넣는다. 무음 충돌 금지.
5. **게임에 없는 소품·빈 배경만 생성 (`generate_cutscene_art`)**:
   - 빈 무대 배경: `role:"backdrop"`, `style:"game"` — 인물·탈것 없는 텅 빈 거리/방. 생성 결과 이미지를 **눈으로 보고** 도로 띠 높이(`fy`)를 읽는다.
   - 소품(트럭·차량·특수 물체): `role:"sprite"`, `style:"game"`, `tiles` 로 현실 비례 지정(사람 키 = 2칸 → 트럭 `tiles:6`, 승용차 `tiles:4`, 큰 괴수 `tiles:4~5`).
   - 큰 걷는 유닛(보스 기계·괴수 등 다리 움직임이 필요한 대형 스프라이트): `author_pixel_art({kind:"walker"})` → `scale:100` 고정.
   - 회상·환영 단독 그림: `style:"illustration"`.

## 3. 자연스러운 물리·타이밍 규칙 (핵심)

컴파일러(`src/editor/cutsceneStage/compile.ts`)와 런타임이 아래 규칙을 지원한다. 단계를 이 규격에 맞춰 짜야 끊김·어색함이 없다.

1. **접촉은 좌표가 아니라 관계로 선언한다**:
   - `enter` / `move` 의 도착점에 `to:{touch:"인물", overlap:0.35, dy:6}` 을 쓰고, 직후 `{do:"expect", touching:["트럭","인물"]}` 으로 실제 겹침을 못 박는다.
   - `dy: 4~6` 은 3/4 탑뷰에서 탈것 바퀴 바닥이 인물 발보다 살짝 아래(가까운 차선)에 오게 해 입체감을 살린다.
2. **충격 순간은 `withPrevious:true` 한 묶음으로 묶는다**:
   - `se`(충돌음) + `flash`(짧은 백색 240~280ms) + `shake`(강도 8~10, `axis:"horizontal"`, 450~500ms) + `fling`(피해자 날아감) + `exit`(탈것 통과)를 같은 묶음에 둔다.
   - 컴파일러가 `flash`/`shake` 를 비대기(`wait:false`)로 내리고, **60ms 짧은 히트스톱** 뒤 `fling`(5구간 포물선 탄도·중심축 회전·불투명 1배 도트 유지)과 `exit` 를 동시에 발사한다.
   - **주의**: `flash`·`shake` 뒤에 불필요한 `wait: 800` 같은 빈 대기를 넣지 않는다 — 충돌 직후 굳어 보인다.
3. **탈것·빠른 물체는 출렁이지 않는다 (`anim:"none"`)**:
   - 트럭·승용차·열차·고속 돌진(≥160px/s)은 컴파일러가 자동으로 발걸음 출렁임(`bob`)을 끄고 단일 네이티브 이징 트윈으로 부드럽게 주행시킨다. 필요하면 `anim:"none"` 을 명시한다.
   - 반대로 걷기 프레임이 없는 생물·괴수가 천천히 걸을 때만 `anim:"bob"` 을 쓴다.
4. **충돌 직전 0.2~0.3초 전조(시선 전환 + 경적)를 둔다**:
   - 인물이 횡단보도 가운데까지 `anim:"walk"` 로 걸어간 뒤 → `pose:"right"`(트럭이 오른쪽에서 올 때)로 돌아보고 → 경적 `se` + 짧은 외침(`autoAdvance:true`) 또는 `wait: 220` → 트럭 `enter` (`ms: 480~550`).
   - 이 짧은 전조가 있어야 트럭이 갑자기 화면에 나타난 느낌이 아니라 «보고 피하지 못한 순간»으로 읽힌다.
5. **화면을 덮고 끝내지 않는다**:
   - `whiteout` 뒤 다른 맵으로 넘어가면 일반 맵 이벤트는 `transfer` 시점에 종료되므로, 전이 직전에 전용 스위치(예: `sw_whiteout_pending`)를 켜 두고 도착 맵에는 그 스위치를 조건으로 거는 `trigger:"auto"`(`once:true`) 이벤트를 두어 `pic90` 흰 막을 페이드아웃·지우기(`erase`)로 걷어 준다(조건 없는 `once:true`는 전이 전 선방문 때 먼저 소모되어 흰 막이 남을 수 있다. 같은 맵에 머물면 `dewhite` 사용).
   - `fade` `out` 으로 끝냈다면 반드시 `fade` `in` 이나 `transfer` 로 복구한다.
   - 대사창이 인물을 가리지 않게 `say.position` 은 기본 `auto` 로 두거나, 인물이 아래쪽(도로)에 있으면 `top` 을 쓴다.

## 4. 장면 유형별 검증된 레시피

### 레시피 A — 트럭 충돌 → 이세계 전생 오프닝
```json
{
  "mapId": "map_start",
  "backdropResourceId": "cutscene_backdrop_street",
  "trigger": "auto",
  "actors": [
    { "name": "인물", "character": { "resourceId": "tex_easyrpg_charset_actor1", "characterIndex": 0 }, "hero": true, "at": { "fx": 0.5, "fy": 0.44 } },
    { "name": "트럭", "resourceId": "cutscene_sprite_truck", "facing": "left" }
  ],
  "steps": [
    { "do": "say", "speaker": "", "text": "오늘도 야근이었다. 얼른 집에 가야지.", "context": "thought", "position": "top" },
    { "do": "move", "actor": "인물", "to": { "fx": 0.5, "fy": 0.68 }, "ms": 1200, "anim": "walk" },
    { "do": "pose", "actor": "인물", "pose": "right" },
    { "do": "se", "resourceId": "cc0-se-osx-bell-01" },
    { "do": "say", "text": "빠아아아앙——!!", "context": "shout", "autoAdvance": true, "position": "top" },
    { "do": "wait", "ms": 200 },
    { "do": "enter", "actor": "트럭", "from": "right", "to": { "touch": "인물", "overlap": 0.35, "dy": 6 }, "ms": 500, "anim": "none" },
    { "do": "expect", "touching": ["트럭", "인물"] },
    { "do": "se", "resourceId": "cc0-se-osx-hit-03", "withPrevious": true },
    { "do": "flash", "color": "white", "ms": 260, "withPrevious": true },
    { "do": "shake", "intensity": 9, "ms": 480, "axis": "horizontal", "withPrevious": true },
    { "do": "fling", "actor": "인물", "dir": "left", "ms": 560, "withPrevious": true },
    { "do": "exit", "actor": "트럭", "exitTo": "left", "ms": 620, "anim": "none", "withPrevious": true },
    { "do": "whiteout", "ms": 800 },
    { "do": "say", "text": "……눈을 떴을 때, 세상은 새하얗게 비어 있었다.", "context": "narration" },
    { "do": "transfer", "mapId": "map_isekai_field", "x": 12, "y": 10, "faceDir": "down", "fadeColor": "white" }
  ]
}
```

### 레시피 B — 실제 맵 위 괴수 난입 + 지형 파괴 (`ghost` + `smash`, 구역 진입 발동)
배경 그림을 깔지 않고 실제 맵 위에 대형 픽처 배우를 띄울 때는 주인공을 `ghost:true` + `tile:{x,y}` 로 등록한다. 특정 구역에 접근할 때 발동하려면 `trigger:"locationEnter"` + `locationId` 또는 `area:{x,y,w,h,name}` 을 사용한다(기본 `once:true`).
```json
{
  "mapId": "map_village",
  "trigger": "locationEnter",
  "area": { "x": 8, "y": 7, "w": 5, "h": 3, "name": "광장 입구" },
  "actors": [
    { "name": "주인공", "ghost": true, "tile": { "x": 10, "y": 8 } },
    { "name": "괴수", "resourceId": "scarloxy-monster-atrox", "facing": "left" }
  ],
  "steps": [
    { "do": "turn", "actor": "주인공", "dir": "right" },
    { "do": "enter", "actor": "괴수", "from": "right", "to": { "at": "주인공", "side": "right", "gap": 10 }, "ms": 900, "anim": "bob" },
    { "do": "smash", "tile": { "x": 12, "y": 7 }, "w": 2, "h": 2, "effect": "explosion", "intensity": 8, "ms": 700 },
    { "do": "animate", "actor": "주인공", "animationId": "anim_scarloxy_fire", "ms": 800, "withPrevious": true },
    { "do": "exit", "actor": "괴수", "exitTo": "left", "ms": 850, "anim": "bob" }
  ]
}
```
- `ghost` 배우에게 `fling` 을 호출하면 컴파일러가 `look(pose:"fallen")` 으로 맵 위 쓰러짐 자세를 적용한다.

### 레시피 C — 대화 중 인게임 흑백 회상 맵 왕복 연출 (In-Game Playable Flashback Map)
주점·야영·대화 도중 과거 동료들과 함께 움직이며 연기하는 다인 회상은 정지 CG 대신 소형 회상 맵으로 왕복 전이한다.
1. **맵 프레이밍(16:9 기둥 띠 방지):** 실내·던전 회상 맵도 **최소 폭 28칸**(`28×15` 이상)으로 만들고, 벽 바깥 여백은 기둥 타일 대신 매끄러운 어둠 공허 타일(예: `48512`)로 채운다.
2. **스위치 기반 대화 재개:** 원맵 대화 이벤트에 진행 스위치(예: `sw_fb_resume_mid`, `sw_fb_resume_end`) 페이지를 나누고, 회상 진입 전 `fadeOut` → `transfer(fade:"none")` 로 회상 맵에 넘긴다. (주의: `project.switches` 배열에 새 스위치를 반드시 등록한다.)
3. **흑백 필름 + 화로 조명:** 회상 맵 `auto` 연출에서 검은 화면이 유지된 채 `m2-046-tint-screen` (`grayscale:100, saturation:0, value:"0,0,0,1"`, `durationMs:0`) 적용 → `fadeIn`. 맵 속성엔 35mm 필름 질감 `postFx` (`intensity:0.52, vignette:0.48, grain:0.12, godRays:0`) + `atmosphereEffects` (`dust`) + 화로/모닥불 `defaultLighting.sources` (`flicker:true`)를 조합해 흑백 명암을 살린다. (대사 중 `letterbox`는 `scene-letterbox-dialogue` 방지를 위해 생략하거나 대사 전에 걷는다.)
4. **동선·시선 위생:** 회상 내 NPC 이동(`moveEvent`)은 의자·텐트·소품 칸을 피한 우회 경로 1회만 넣고(중복 삽입 금지), 말하기 전 화자→청자 방향을 맞춘다(`lintScenePolish` 0건 유지).
5. **복귀 시 완전 원복(필수):** 회상 종료 시 `fadeOut` → 원맵 재개 스위치 ON → **원맵 BGM 명시 복원**(`playAudio`) → 흑백 톤 해제(`grayscale:0, saturation:100` — 암전 유지 또는 복귀 `fadeIn` 뒤) → 원맵 `transfer`(도착 방향 명시, 예: `down`) → `fadeIn`으로 대화를 이어 간다.

## 5. 하지 말 것

- **`script_cutscene` 으로 `picture move` 좌표를 직접 계산하지 않는다.** 그림 크기가 바뀌면 트럭이 인물을 비껴가거나 공중에서 폭발한다.
- **배경 그림이 화면을 덮는 컷신을 위해 현대 거리 맵을 새로 짓지 않는다.** 컷신 이벤트는 시작 맵 등 기존 맵에 두고, 끝나면 `transfer` 로 실제 게임 맵에 보낸다.
- **`say` 에 `withPrevious:true` 를 붙이지 않는다.** 대사는 플레이어 입력을 기다리므로 동시 실행이 불가능해 거부된다.
- **몬스터·사람을 `generate_cutscene_art` 로 새로 뽑지 않는다.** 게임 내장 도트·Actor1 과 화풍이 어긋난다.
- **충돌 전용 옛 도구 `script_cutscene_impact` 를 새로 쓰지 않는다.** `script_cutscene_staged` 로 통합되었다.

## 6. 완료 전 확인

1. `preview_cutscene({mapId, eventId})` 를 **반드시** 호출해 6컷 접촉 시트와 겹침 진단(`impactOverlap`)을 눈으로 확인한다.
2. `impactOverlap` 이 0.12 미만이거나 «겹치지 않습니다» 경고가 뜨면 `to:{touch, overlap:0.35}`·`dy`·`facing` 방향을 고쳐 다시 컴파일한다.
3. 트럭·차량 그림의 `facing` 이 실제 진입 방향(`from:"right"` → `facing:"left"`, `from:"left"` → `facing:"right"`)과 일치하는지 확인한다(뒤로 후진 돌진 방지).
4. 마지막 단계가 `whiteout` / `fade out` 인 채로 끝나지 않고 `dewhite` / `fade in` / `transfer` 로 화면이 복귀하는지 확인한다.
