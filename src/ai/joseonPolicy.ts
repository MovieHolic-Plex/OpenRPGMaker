// 조선(바람의나라풍) 칩셋 joseon_baram(계열 oprn-joseon) 조수 연결 — 번들에 있는 칩셋·완성 장소를 «있는 것»으로 알게 한다.
// 배경(2026-10-07 space-craft 무림 과제 4회·조선 칩셋 전수): 시스템 프롬프트·실내 정책 어디에도 joseon_baram 이 없었고
// (실내 정책은 «모든 새 실내 = atlas_biome_interior»), 장소 검색에 「객잔」「한옥」「사극」이 0건이라 조수가 조선 주막·민가 15곳을
// 한 번도 쓰지 않았다. jpCityPolicy.ts 의 포인터 줄과 같은 모양이다.
// build_hand_interior_room·author_village·author_beodeul_town 은 이 칩셋을 짓지 못한다 — 완성 장소 가져오기와 조각 찍기가 길이다.

export const JOSEON_TILESET_ID = "joseon_baram";

/** 시스템 프롬프트 한 줄(공간 작업일 때) — 칩셋이 있다는 사실과 길을 알린다. */
export const JOSEON_POINTER_LINE =
  "조선·한국 전통·사극·바람의나라풍(고구려·삼국 포함) 마을·궁·실내·사냥터·동굴은 번들 칩셋 joseon_baram(계열 oprn-joseon)으로 짓는다 — 버들항·실내 v5·숲마을 칩셋으로 대신 깔지 않는다. "
  + "새 야외 마을·거리는 정적 스냅샷을 복붙하지 말고 lay_village_canvas(또는 make_place style:\"joseon\" + spec.villageCanvas)로 곡선 길·강·연못·건물·담·소품을 직접 설계한다(359종 야외 키트·19종 오토타일 지원). "
  + "국내성·사냥터·동굴·실내 방(민가·주막·대장간·약방·서당·관아·궁 어좌전·회랑·침전·서고) 등 완성 장소가 명시 필요할 때만 list_spatial_designs({kind:\"place\", query:\"조선\"}) / import_region_reference({id}) 를 쓴다. "
  + "들어갈 수 있는 집은 list_joseon_doors({mapId}) 로 건물 문(문 칸·디딤돌·이름)을 보고 link_joseon_interior({mapId, door, place:\"joseon-in-inn-22x16\"}) 한 번으로 방을 가져와 잇는다(create_transfer_pair 로 디딤돌에 발판을 깔지 않는다 — 들어가기는 디딤돌에서 문 쪽으로 밀 때만이다). "
  + "부분 수정·추가 배치는 fill_region·stamp_object({objectId:\"kit:joseon_baram/jb-…\"}) 로 한다. "
  + "build_hand_interior_room·author_village·author_beodeul_town 은 이 칩셋 베이스 맵을 직접 짜지 못한다(단, 다른 버들류 시트 맵 위에 한옥·조선 기물을 스탬프 이식해 섞는 것은 가능).";
