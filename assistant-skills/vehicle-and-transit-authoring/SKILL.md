---
name: vehicle-and-transit-authoring
description: Use when placing ridable vehicles (boat, ship, airship with mode7, chocobo, minecart, raft) with place_vehicle, or setting up moving street traffic, buses, trams, commuter trains, and subways on modern_city or jp_city maps with inspect_map_transit, set_street_traffic, and set_map_transit. 배·비행선·초코보·광산 수레·뗏목 배치나 도시 차 흐름·버스·노면전차·지하철/전철 노선 설치 시.
---

# 탈것과 교통 노선 설치 (`vehicle-and-transit-authoring`)

플레이어가 직접 타는 **탑승 탈것(`place_vehicle`)** 과 도시·역 맵을 실제로 달리는 **교통·대중교통(`set_street_traffic` · `set_map_transit`)** 설치 지침이다(`read_assistant_skill({id:"vehicle-and-transit-authoring"})`).

## 1. 어떤 도구를 쓰나 (4갈래 분기)

| 만들고 싶은 것 | 정본 도구 / 스킬 | 핵심 동작 |
|---|---|---|
| **직접 타고 이동하는 탈것** (소형선·대형선·비행선·초코보·광산 수레·뗏목) | `place_vehicle` | 확인 키로 탑승·하차, 지형 `vehiclePassage`·레일 따라 이동 |
| **거리 차 흐름·교차로 회전·버스·노면전차·지하철** | `inspect_map_transit` → `set_street_traffic` 또는 `set_map_transit` | 차선 주행, 사람 앞에서 정차, 정류장 문 열림·`board` 탑승 이동 |
| **세워 둔 주차 차량(움직임 없음)** | 타일셋 키트 `stamp_object` | 조용한 이야기 맵·주차장 장식(`scene-moving-vehicle` 회피) |
| **트럭·차량이 주인공에게 돌진해 충돌** | `staged-cutscene-choreography` 스킬 (`script_cutscene_staged`) | `map.transit` 차량은 사람 앞에서 멈추므로 충돌 연출엔 픽처 무대 컷신 사용 |

## 2. 탑승형 탈것 (`place_vehicle`)

한 종류당 프로젝트에 1대이며, 같은 `vehicle` 로 다시 부르면 자리를 옮긴다.

| `vehicle` | 이름 | 기본 시트·칸(`characterIndex`) | 통행·배치 조건 |
|---|---|---|---|
| `boat` | 소형선 | `Vehicles` #0 | `vehiclePassage.boat` 가 참인 물 칸(해안·부두 바로 앞 물 칸에 배치) |
| `ship` | 대형선 | `Vehicles` #1 | `vehiclePassage.ship` 가 참인 바다 칸 |
| `raft` | 뗏목 | `Vehicles` #0 | `vehiclePassage.raft` 가 참인 강·얕은 물(바다 불가) |
| `airship` | 비행선 | `Vehicles` #2 | 벽·물 위 비행, 착륙 가능한 평지(`airshipLand`)에 배치. `flightView:"mode7"` 로 FF6식 원근 비행 시점 켜기(`"flat"` 해제) |
| `chocobo` | 초코보 | `Animal` #5 | 걸을 수 있는 칸 + 숲(막힌 숲 포함), 물·산 불가, 2배속 |
| `cart` | 광산 수레 | `Vehicles` #5 | 칸 이름에 `선로`·`레일`·`궤도` 가 있거나 `vehiclePassage.cart` 인 칸, 2배속 |

- **수상 탈것(`boat`·`ship`·`raft`) 물 전용 강제:** `boat`·`ship`·`raft` 는 물 칸이 아닌 육지에 배치하려 하면 `place_vehicle` 이 `invalid-vehicle-terrain` 오류로 거절하며(가까운 물 칸 후보 좌표를 함께 제안), 런타임에서도 물 위가 아니면 탑승이 차단된다. 월드맵 키트 맵은 지형 태그가 이미 붙어 있지만 일반 맵의 물·강 타일에 태그가 없으면 `set_tile_rules` 의 `terrainTag`(DB 지형 레코드 번호 1부터)로 연결한 뒤 배치한다.
- **하차 가능성:** 배·뗏목은 플레이어가 해안(걸을 수 있는 칸)에서 정면으로 조사해 타고 다시 해안으로 내릴 수 있도록 **육지 바로 인접한 물 칸**에 세운다. 비행선은 `airshipCanLand` 평지에 세우며 `flightView:"mode7"` 시 지면 원근 + 상층 건물/나무 2.5D 입체 팝업 + 2단 구름·운해 + 부유 비행선·그림자가 자동 적용된다. `flightAltitude:"low"|"high"` 로 기본 고도를 지정할 수 있으며 비행 중 `E`/`PageUp`(상승)·`Q`/`PageDown`(하강)으로 실시간 전환된다.

## 3. 도시 교통·버스·노면전차·지하철 (`inspect_map_transit` → `set_street_traffic` / `set_map_transit`)

1. **먼저 도로·레일 띠 좌표를 본다 (`inspect_map_transit`):**
   - 감으로 좌표를 적지 말고 `inspect_map_transit({mapId})` 로 1층 차도 띠(`roadBands`), 2층 노면전차 레일(`tramBands`), 1층 지하철/전철 선로(`trackBands`) 좌표와 가장자리 연결 여부를 확인한다.
2. **표준 도시 거리 원큐 설치 (`set_street_traffic`):**
   - `modern_city`(우측통행) · `jp_city`(좌측통행) 거리에서 차도·교차로 90° 회전(방향지시등 포함)·시내버스·2층 노면전차·1층 지하철을 한 번에 깐다.
   - `density`: `"sparse"`(10초 간격, 주택가) · `"normal"`(6초) · `"busy"`(4초, 번화가).
   - 불필요한 요소는 `includeTurns:false`, `includeBus:false`, `includeTram:false`, `includeSubway:false` 로 끈다.
3. **정류장·탑승 이동·맞춤 노선 (`set_map_transit`):**
   - **차 흐름 + 버스 정류장:** `auto:{headwaySec, vehicles, busStops:[{x, y, at:"center", name, waitSec, board:{mapId,x,y,dir}}]}`. `(x, y)` 는 보도가 아니라 **버스 머리가 서는 차선 칸**이며, `at:"center"` 를 주면 버스 문(몸 가운데)이 정문·정류장 표지 앞에 정확히 선다.
   - **노면전차:** 2층에 `jp-tram-rail-h`/`-v` 를 맵 끝→끝으로 깐 뒤 `auto:{tram:true, tramStops:[{x, y, at:"center", name, board}]}`. 복선(6칸 이내 나란한 2줄)이면 양방향, 단선이면 한 방향만 돈다.
   - **지하철·전철 승강장:** 1층 `jp-subway-track`(2줄, 맵 끝→끝)이 있으면 `auto:{subway:{vehicle:"jp-subway"|"jp-train-commuter", stopName, centerX, waitSec:12, board:{mapId,x,y,dir}}}` 하나로 30칸 열차가 맵 밖에서 들어와 승강장 가운데(`centerX`)에 서서 문을 연다.
   - **장면 연동 스위치 (수동 `routes`):** 컷신에서 «열차가 지금 들어온다»·«주인공이 탄 뒤 출발»을 연출하려면 수동 `routes[]` 에 `callSwitch`(켜질 때만 새 차 출발)와 `stops[].departSwitch`(켜지면 1.5초 안에 문 닫고 출발)를 건다.
4. **차량 ID와 노선 종류 일치:**
   - `road`: 승용·택시·경차·스쿠터·트럭 (`jp-car-*`, `jp-car-taxi`, `jp-truck-kei`, `jp-truck-box` / `mc-veh-sedan-*`, `mc-veh-car2-*`, `mc-veh-taxi-b`, `mc-veh-police-a`, `mc-veh-van-a`, `mc-veh-truck-a`, `mc-veh-ambulance-a`, `mc-veh-firetruck-b`, `mc-veh-scooter-delivery`)
   - `bus`: `jp-bus-city`, `mc-veh-bus-a`
   - `tram`: `jp-tram` · `train`: `jp-train-commuter` · `subway`: `jp-subway`

## 4. 실전 도구 호출 레시피

### 레시피 A — 월드맵 항구 배 + 원근 비행선 배치
```ts
place_vehicle({ vehicle: "boat", mapId: "map_world", x: 18, y: 24 })
place_vehicle({ vehicle: "airship", mapId: "map_world", x: 22, y: 19, flightView: "mode7" })
```

### 레시피 B — 일본 상가 거리 교통 + 버스 탑승 + 지하철 승강장
```ts
inspect_map_transit({ mapId: "map_street" })
set_map_transit({
  mapId: "map_street",
  auto: {
    headwaySec: 8,
    vehicles: ["jp-car-white", "jp-car-silver", "jp-car-taxi", "jp-truck-box", "jp-truck-kei"],
    busStops: [{ x: 24, y: 18, at: "center", name: "역 앞", waitSec: 5, board: { mapId: "map_harbor", x: 10, y: 14, dir: "up" } }],
  },
})
set_map_transit({
  mapId: "map_subway_platform",
  auto: {
    subway: { vehicle: "jp-subway", name: "사쿠라선", stopName: "사쿠라역", centerX: 16, waitSec: 12, board: { mapId: "map_downtown", x: 12, y: 8, dir: "down" } },
  },
})
```

## 5. 하지 말 것

- **조용한 이야기 맵에 배경 교통을 깔지 않는다 (`scene-moving-vehicle`):** `game-scene-polish` 6절 규칙대로, 교통·열차가 장면의 요점일 때만 설치한다. 긴급차(`mc-veh-police-a`/`ambulance`/`firetruck`)를 차도에 세워 두거나 조용한 일상에 섞지 않는다.
- **보도·승강장 칸 좌표를 정류장으로 주지 않는다:** `busStops`/`tramStops` 는 반드시 차선·레일 칸 좌표다(`invalid-args` 거절).
- **에러 코드를 무시하고 넘기지 않는다:**
  - `no-road` / `no-rail`: 1층 차도(`jp-lane-road`·`mc:road`) 또는 2층 레일·1층 선로가 맵 가장자리→가장자리까지 끊기지 않게 잇는다.
  - `off-road` / `off-track`: 수동 `routes` 경로의 머리 행(가로)은 2줄 차도/선로의 **위쪽 행**, 머리 열(세로)은 **왼쪽 열**이어야 몸 폭 2칸이 길 안에 들어온다.
- **지상 지하철 출입구(`jp-subway-entrance`)에 `set_map_transit` 을 쓰지 않는다:** 출입구 계단은 일반 `transfer` 이동 이벤트로 콘코스·승강장 맵과 잇고, `set_map_transit` 은 승강장 맵 선로에만 건다.
- **충돌 컷신을 `map.transit` 으로 만들지 않는다:** `map.transit` 차량은 보행자·주인공 앞에서 자동 정지한다. 트럭 충돌 장면은 `staged-cutscene-choreography` 스킬을 쓴다.

## 6. 완료 전 확인

1. `place_vehicle`: 반환 `warnings` 가 비어 있고(통행·착륙 가능 지형), 배·뗏목은 육지에서 정면으로 탑승 가능한 인접 물 칸인지 확인한다.
2. `inspect_map_transit` (설치 후 재호출): `problems` 0건, 120초 시뮬레이션에서 `vehicles > 0` 및 `stuck` 0건, 정류장 요약 `서면 몸 x a~b` 가 승강장·정문 앞에 정확히 맞는지 확인한다.
3. `run_lint`: 이야기 맵의 불필요한 `scene-moving-vehicle` 경고 및 `board` 목적지 맵/좌표 유효성을 확인한다.
