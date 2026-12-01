<!-- kr-road-kits:start -->
## 한국 다차선 도색 차도 키트 4종 (`mc-prop-kr-road-6lane` · `4lane` · `2lane-ew` · `2lane-ns`)

tilesetId `modern_city` · 이미지 `public/assets/modern-city/modern-city-chipset.png`(판본 SHA256 `06ec0eddc706bafa…`, 16px 칸, 한 줄 `48`칸, 0기준). 한국 도시 거리 구성기(`compose_modern_city_street` / `modernCityKoreanGround.ts`)와 수동 배치가 공용으로 쓰는 **1층(`lowerTiles`) 전용 도색 차도 단면 키트**다. 백색 점선 차선 분리선과 황색 복선 중앙선이 아스팔트에 직접 구워져 있다.

| 키트 ID | 이름 | 크기(칸) | 층·통행 | 반복 방향·보폭 | 최소 크기 |
|---|---|---|---|---|---|
| `mc-prop-kr-road-6lane` | 한국 왕복 6차선 아스팔트 대로 차도 단면 | 2×6 | 1층(`lowerTiles`)·네 방향 걸음 | 가로 `x += 2` (원점 `(x, roadTop)`) | 세로 6칸 고정, 가로 ≥2칸 |
| `mc-prop-kr-road-4lane` | 한국 왕복 4차선 아스팔트 차도 단면 | 2×4 | 1층(`lowerTiles`)·네 방향 걸음 | 가로 `x += 2` (원점 `(x, roadTop)`) | 세로 4칸 고정, 가로 ≥2칸 |
| `mc-prop-kr-road-2lane-ew` | 한국 동서향 2차선 아스팔트 차도 단면 | 2×2 | 1층(`lowerTiles`)·네 방향 걸음 | 가로 `x += 2` (원점 `(x, roadTop)`) | 세로 2칸 고정, 가로 ≥2칸 |
| `mc-prop-kr-road-2lane-ns` | 한국 남북향 2차선 아스팔트 차도 단면 | 2×2 | 1층(`lowerTiles`)·네 방향 걸음 | 세로 `y += 2` (원점 `(roadLeft, y)`) | 가로 2칸 고정, 세로 ≥2칸 |

### 1. 반복 원점·실행 순서·고정/반복 분리 (`AI-REFERENCE-CONTRACT` 2·5항)
1. **반복 조각(직선 차도 단면)**:
   - 왕복 6차선 가로 대로: `mc-prop-kr-road-6lane`(2×6)을 원점 `(x, roadTop)`에 두고 `x`를 **2씩** 올리며 찍는다(행 0~2 상행 3차로·백색 점선, 행 2·3 경계 황색 복선 중앙선, 행 3~5 하행 3차로). 홀수 잔여 1칸만 남았을 때는 열 0(`dx=0`) 한 줄만 마감한다.
   - 왕복 4차선 가로 간선: `mc-prop-kr-road-4lane`(2×4)을 원점 `(x, roadTop)`에 두고 `x`를 **2씩** 올리며 찍는다(행 0·1 상행 2차로, 가운데 황색 복선 중앙선, 행 2·3 하행 2차로).
   - 동서향 2차선 이면도로: `mc-prop-kr-road-2lane-ew`(2×2)를 원점 `(x, roadTop)`에 두고 `x`를 **2씩** 올리며 찍는다.
   - 남북향 2차선 이면도로: `mc-prop-kr-road-2lane-ns`(2×2)를 원점 `(roadLeft, y)`에 두고 `y`를 **2씩** 올리며 찍는다.
2. **고정 조각(연석·횡단보도·교차로 중심 — 반복 금지)**:
   - 차도 단면 반복은 **횡단보도 바깥 칸에서 멈춘다**. 교차로 중심 직사각형(`roadLeft..roadRight × roadTop..roadBottom`)은 차선 도색이 겹치지 않도록 무지 아스팔트(`1`)로 채우고, 네 변 바깥 한 줄에 고정 횡단보도(`5` 세로줄 / `6` 가로줄)를 둔다.
   - 차도 바깥 경계 1줄은 연석(북 `9`·남 `10`·서 `11`·동 `12`)과 네 모서리(`13`·`14`·`15`·`16`)로 마감한다. 차도 키트에는 건물 문·문 앞 접근칸·전이 이벤트가 없으며, 건물 문 앞 접근칸은 반드시 연석 바깥 보도(`7`) 위에 있어야 한다.
3. **최소 크기와 금지 조건**:
   - `mc-prop-kr-road-6lane`은 세로 6칸 미만, `mc-prop-kr-road-4lane`은 세로 4칸 미만, `2lane`은 폭 2칸 미만으로 행/열을 잘라 쓰지 않는다(`E_LANE_ROW_TRUNCATED` — 중앙선 비대칭·절단 발생).
   - 네 키트 모두 1층(`lowerTiles`) 전용이다. 3층(`upperTiles`)에 찍거나 1층을 `-1`로 비우면 안 된다(`E_ROAD_IN_UPPER_LAYER`).
   - 교차로 중심이나 횡단보도 칸 위에 차도 단면 키트를 덮어 찍어 황색 중앙선이 횡단보도를 관통하게 두지 않는다(`E_CROSSWALK_OVERWRITTEN`).

### 2. 키트별 전체 배열과 0기준 원본 칸 사전 (`AI-REFERENCE-CONTRACT` 1항)
**`mc-prop-kr-road-6lane`** (2×6칸, `한국 왕복 6차선 아스팔트 대로 차도 단면`)
```json
{"kit":"mc-prop-kr-road-6lane","tiles":[[20153,20154],[20155,20156],[20157,20158],[20159,20160],[20161,20162],[20163,20164]],"upperTiles":[[-1,-1],[-1,-1],[-1,-1],[-1,-1],[-1,-1],[-1,-1]]}
```

**`mc-prop-kr-road-4lane`** (2×4칸, `한국 왕복 4차선 아스팔트 차도 단면`)
```json
{"kit":"mc-prop-kr-road-4lane","tiles":[[20145,20146],[20147,20148],[20149,20150],[20151,20152]],"upperTiles":[[-1,-1],[-1,-1],[-1,-1],[-1,-1]]}
```

**`mc-prop-kr-road-2lane-ew`** (2×2칸, `한국 동서향 2차선 아스팔트 차도 단면`)
```json
{"kit":"mc-prop-kr-road-2lane-ew","tiles":[[20165,20166],[20167,20168]],"upperTiles":[[-1,-1],[-1,-1]]}
```

**`mc-prop-kr-road-2lane-ns`** (2×2칸, `한국 남북향 2차선 아스팔트 차도 단면`)
```json
{"kit":"mc-prop-kr-road-2lane-ns","tiles":[[20169,20170],[20171,20172]],"upperTiles":[[-1,-1],[-1,-1]]}
```

원본 시트 0기준 칸·픽셀 좌표 및 엔진 층·통행 사전(총 28칸):
```json
[{"id":20153,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (0,0)","sourceTile":[41,419],"sourcePixel":[656,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20154,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (1,0)","sourceTile":[42,419],"sourcePixel":[672,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20155,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (0,1)","sourceTile":[43,419],"sourcePixel":[688,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20156,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (1,1)","sourceTile":[44,419],"sourcePixel":[704,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20157,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (0,2)","sourceTile":[45,419],"sourcePixel":[720,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20158,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (1,2)","sourceTile":[46,419],"sourcePixel":[736,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20159,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (0,3)","sourceTile":[47,419],"sourcePixel":[752,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20160,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (1,3)","sourceTile":[0,420],"sourcePixel":[0,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20161,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (0,4)","sourceTile":[1,420],"sourcePixel":[16,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20162,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (1,4)","sourceTile":[2,420],"sourcePixel":[32,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20163,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (0,5)","sourceTile":[3,420],"sourcePixel":[48,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20164,"label":"한국 왕복 6차선 아스팔트 대로 차도 단면 (1,5)","sourceTile":[4,420],"sourcePixel":[64,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20145,"label":"한국 왕복 4차선 아스팔트 차도 단면 (0,0)","sourceTile":[33,419],"sourcePixel":[528,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20146,"label":"한국 왕복 4차선 아스팔트 차도 단면 (1,0)","sourceTile":[34,419],"sourcePixel":[544,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20147,"label":"한국 왕복 4차선 아스팔트 차도 단면 (0,1)","sourceTile":[35,419],"sourcePixel":[560,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20148,"label":"한국 왕복 4차선 아스팔트 차도 단면 (1,1)","sourceTile":[36,419],"sourcePixel":[576,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20149,"label":"한국 왕복 4차선 아스팔트 차도 단면 (0,2)","sourceTile":[37,419],"sourcePixel":[592,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20150,"label":"한국 왕복 4차선 아스팔트 차도 단면 (1,2)","sourceTile":[38,419],"sourcePixel":[608,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20151,"label":"한국 왕복 4차선 아스팔트 차도 단면 (0,3)","sourceTile":[39,419],"sourcePixel":[624,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20152,"label":"한국 왕복 4차선 아스팔트 차도 단면 (1,3)","sourceTile":[40,419],"sourcePixel":[640,6704],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20165,"label":"한국 동서향 2차선 아스팔트 차도 단면 (0,0)","sourceTile":[5,420],"sourcePixel":[80,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20166,"label":"한국 동서향 2차선 아스팔트 차도 단면 (1,0)","sourceTile":[6,420],"sourcePixel":[96,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20167,"label":"한국 동서향 2차선 아스팔트 차도 단면 (0,1)","sourceTile":[7,420],"sourcePixel":[112,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20168,"label":"한국 동서향 2차선 아스팔트 차도 단면 (1,1)","sourceTile":[8,420],"sourcePixel":[128,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20169,"label":"한국 남북향 2차선 아스팔트 차도 단면 (0,0)","sourceTile":[9,420],"sourcePixel":[144,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20170,"label":"한국 남북향 2차선 아스팔트 차도 단면 (1,0)","sourceTile":[10,420],"sourcePixel":[160,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20171,"label":"한국 남북향 2차선 아스팔트 차도 단면 (0,1)","sourceTile":[11,420],"sourcePixel":[176,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}},{"id":20172,"label":"한국 남북향 2차선 아스팔트 차도 단면 (1,1)","sourceTile":[12,420],"sourcePixel":[192,6720],"home":"lower","priority":"lower","passability":{"up":true,"down":true,"left":true,"right":true}}]
```

### 3. 완전한 조립 예제 — 12×12 왕복 4차선 × 2차선 사거리 (`AI-REFERENCE-CONTRACT` 3·4항)
입력 조건: 맵 `12×12`(16px), 가로 왕복 4차선 간선도로(`y = 4..7`, 서쪽 구간 `x = 0..3`, 동쪽 구간 `x = 8..11`), 세로 왕복 2차선 도로(`x = 5..6`, 북쪽 `y = 0..2`, 남쪽 `y = 9..11`), 횡단보도(`x = 4, 7` 및 `y = 3, 8`), 연석과 보도(`7`). 완성 그림은 `mc-img-kr-road-example`(`/assets/modern-city-kr-road-references/kr-road-example.png`)이다.

전체 정답 배열(`lowerTiles` 12×12 행 배열, `upperTiles`는 전 칸 `-1`):
```json
{"width":12,"height":12,"lowerTiles":[[7,7,7,7,11,20169,20170,12,7,7,7,7],[7,7,7,7,11,20171,20172,12,7,7,7,7],[7,7,7,7,11,1,1,12,7,7,7,7],[9,9,9,9,13,6,6,14,9,9,9,9],[20145,20146,20145,20146,5,1,1,5,20145,20146,20145,20146],[20147,20148,20147,20148,5,1,1,5,20147,20148,20147,20148],[20149,20150,20149,20150,5,1,1,5,20149,20150,20149,20150],[20151,20152,20151,20152,5,1,1,5,20151,20152,20151,20152],[10,10,10,10,15,6,6,16,10,10,10,10],[7,7,7,7,11,1,1,12,7,7,7,7],[7,7,7,7,11,20169,20170,12,7,7,7,7],[7,7,7,7,11,20171,20172,12,7,7,7,7]],"upperTiles":[[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1]]}
```

### 4. 정상/오류 변조 실험·검출 범위·엔진 층 대조 (`AI-REFERENCE-CONTRACT` 6·7·8항)
- **정상/오류 나란한 그림**: `mc-img-kr-road-errors`(`/assets/modern-city-kr-road-references/kr-road-errors.png`). 실제 정답 배열에 3종 변조를 가해 자동 검사기로 검출한 결과 총 **12칸** 오류·**2048px** 화소 불일치를 확인했다:
  - `E_LANE_ROW_TRUNCATED`: `(0,5),(1,5),(0,6),(1,6)` 4칸을 보도 `7`로 잘라 황색 복선 중앙선 행이 소실됨.
  - `E_ROAD_IN_UPPER_LAYER`: `(5,0),(6,0),(5,1),(6,1)` 4칸을 `upperTiles`로 옮기고 `lowerTiles = -1`로 비워 1층 결손 발생.
  - `E_CROSSWALK_OVERWRITTEN`: 서쪽 횡단보도 `(4,4)..(4,7)` 4칸 위에 `mc-prop-kr-road-4lane` 열을 덮어 찍어 횡단보도가 끊김.
- **자동 검사 범위**: 구조(키트 행 온전성·교차로/횡단보도 분리)·층(`lowerTiles` 배치·`-1` 금지)·통행(전 칸 네 방향 걸음)만 기계 검증한다. 차량 이동 연출·신호등 이벤트·미적 구도는 구조 검사 통과로 대신 주장하지 않는다.
- **엔진 층 판정 전/후 대조**: `bake_kr_regional_w1.py`가 굽는 차도 칸 28개 전부를 `tileMeta.defaultLayer = "lower"`, `priority = "lower"`, `passability = {up:true,down:true,left:true,right:true}`로 구웠고 `passabilityOf`·`tileLayerPolicy`·`mapUpperTileDepth` 기준 불일치 **0건**임을 검증했다(도쿄 2층 투명 오버레이 중앙선과 달리 아스팔트 불투명 1층 칸에 도색이 통합되어 있어 1층에 단독 배치한다).
<!-- kr-road-kits:end -->
