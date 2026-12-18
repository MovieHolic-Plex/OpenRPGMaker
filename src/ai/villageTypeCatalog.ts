// 마을 종류 카탈로그(2026-10-22) — 「사이버펑크 마을」「조선 장터 마을」 같은 요청 한 마디를 칩셋 계열 + 시공 도구 + 선택지로 옮기는 한 장의 표.
// 사용자 목표: 조수가 현대·중세·고대·미래 수십 가지 마을을 지을 수 있어야 한다. 시공기는 칩셋마다 이미 있다(버들항 author_beodeul_town,
// 테마 칩셋 compose_*_map, 일본 compose_jp_region, 조선 등록 장소). 빠져 있던 것은 «어느 요청이 어느 시공기·선택지로 가는가»와
// «그림이 없는 종류를 정직하게 말하기»였다. 이 표가 그 둘의 정본이다 — find_village_type 도구·의도 노트(plainTurn)·검수 페이지가 같이 읽는다.
// 상태: ready = 지금 한 번에 지어진다 · partial = 짓되 한 가지가 빠진다(gap 에 적는다) · needs-art = 그 시대 그림이 없다(짓지 말고 말한다).
// 주의: 이 파일의 문장은 모델 지시문에 실린다 — PAW 전용 게이트 낱말(현·대·모·던 이어 쓴 말, 영어 m-o-d-e-r-n)을 문장에 쓰지 않는다.
// 2026-12-03: 65개 정규식(words: RegExp)을 구조화된 키워드 배열(keywords: readonly string[])로 치환.

export type VillageEra = "ancient" | "medieval" | "eastasia" | "industrial" | "today" | "future" | "fantasy";
export type VillageTypeStatus = "ready" | "partial" | "needs-art";

export interface VillageType {
  readonly id: string;
  readonly ko: string;
  readonly era: VillageEra;
  /** 타일셋 id. needs-art 는 null(가장 가까운 칩셋은 nearest 의 종류로). */
  readonly chipset: string | null;
  readonly status: VillageTypeStatus;
  /** 짓는 순서 한 줄 — 도구 이름과 인자. */
  readonly recipe: string;
  /** 검색·일치용 정본 키워드(소문자·정규식 없음). 가장 길게 맞은 종류가 이긴다. */
  readonly keywords: readonly string[];
  /** 빠진 그림(partial·needs-art). */
  readonly gap?: string;
  /** 그림 묶음 id — 같은 묶음을 그리면 함께 풀리는 종류를 센다(검수 페이지의 그림 우선순위). */
  readonly gapId?: string;
  /** needs-art 일 때 대신 지을 수 있는 가장 가까운 종류 id. */
  readonly nearest?: readonly string[];
}

export const VILLAGE_ERA_LABEL: Record<VillageEra, string> = {
  ancient: "선사·고대",
  medieval: "중세 서양",
  eastasia: "동아시아 옛날",
  industrial: "근대·산업",
  today: "오늘날",
  future: "미래·SF",
  fantasy: "판타지",
};

export const ART_GAPS: Record<string, string> = {
  "viking-kit": "바이킹 롱십(용머리 배)·용머리 회관(설원 계열)",
  "roman-civic-kit": "로마 공공 건물 — 신전 정면·원형극장·열주 거리·수도교(버들항 계열)",
  "beodeul-town-wall": "버들항 성벽·성문·망루(마을을 두르는 벽)",
  "murim-kit": "무림(중국 무협) 칩셋 굽기 — 객잔·문파 산문·수향 다리",
  "underwater-kit": "해저 돔 칩셋 — 유리 돔·산호 바닥·잠수정 부두",
  "elf-tree-kit": "엘프 나무 위 마을 조각 — 큰 나무 줄기 집·흔들다리(버들항 결)",
  "mine-kit": "광산 입구·광차 선로·갱목(버들항 결)",
  "korea-today-kit": "한국 동네 칩셋 — 빌라·골목 상가·한글 간판 없는 가게",
  "american-town-kit": "미국 소도시 칩셋 — 목조 2층집·잔디 앞마당·식당",
  "wizard-village-kit": "마법 마을 거리 조각(호그스미드풍 상점 줄)",
  "dwarf-kit": "드워프 산악 요새 바깥 — 바위 문·용광로 굴뚝",
};

const T = (t: VillageType): VillageType => t;

export const VILLAGE_TYPES: readonly VillageType[] = [
  // ── 선사·고대 ──
  T({ id: "prehistoric-hut-village", ko: "원시 움집 마을", era: "ancient", chipset: "prehistoric", status: "ready",
    recipe: "create_map({tilesetId:\"prehistoric\"}) → compose_prehistoric_map({style:\"village\"})",
    keywords: ["원시 마을", "원시 부락", "원시 부족", "움집", "선사 마을", "선사 시대 마을", "석기 마을", "석기 시대 마을", "부족 마을", "stone age village", "primitive village"] }),
  T({ id: "prehistoric-swamp", ko: "늪가 원시 부락", era: "ancient", chipset: "prehistoric", status: "ready",
    recipe: "create_map({tilesetId:\"prehistoric\"}) → compose_prehistoric_map({style:\"swamp\"})",
    keywords: ["원시 늪", "선사 늪", "석기 늪", "원시 습지", "선사 습지", "늪가 원시 부락", "늪 원시 부락"] }),
  T({ id: "prehistoric-volcano", ko: "화산 골짜기 부족", era: "ancient", chipset: "prehistoric", status: "ready",
    recipe: "create_map({tilesetId:\"prehistoric\"}) → compose_prehistoric_map({style:\"volcano\"})",
    keywords: ["원시 화산", "선사 화산", "공룡 화산", "화산 부족", "화산 골짜기 부족"] }),
  T({ id: "roman-city", ko: "고대 로마 도시", era: "ancient", chipset: null, status: "needs-art",
    recipe: "그림 없음 — 버들항 블록 도시(author_beodeul_town theme:\"city\")는 목골집·성당·깃발이 섞인 중세 도시로 읽힌다(적대 검수 r4)",
    keywords: ["로마 도시", "로마 마을", "로마풍 도시", "로마풍 마을", "로마식 도시", "고대 로마", "고대 그리스", "그리스 도시", "폴리스", "roman city", "roman town"],
    gap: "로마 공공 건물(신전 정면·원형극장·열주 거리·수도교) 그림이 없다", gapId: "roman-civic-kit", nearest: [] }),
  T({ id: "ruins-village", ko: "고대 신전 폐허 마을", era: "ancient", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({quarter:\"temple-ruins\", theme:\"river\", water:\"none\", terrain:\"flat\", form:\"scatter\", roofs:\"moss\", forestType:\"mixed\", houseCount:3, width:60, height:46}) → dress_village_quarter({mapId, quarter:\"temple-ruins\"}) — 판석 마당 위에 소신전·사당·기둥·무너진 벽·사이프러스를 한 덩이로(마당·샛길은 도구가 깐다)",
    keywords: ["신전 폐허", "신전 유적", "고대 유적", "고대 폐허", "유적 마을", "폐허가 된 신전", "폐허 된 신전", "temple ruin", "temple ruins"] }),
  T({ id: "oasis-village", ko: "사막 오아시스 마을", era: "ancient", chipset: "desert_east", status: "ready",
    recipe: "create_map({tilesetId:\"desert_east\"}) → compose_desert_east_map({kind:\"oasis\"})",
    keywords: ["오아시스", "사막 마을", "사막 촌", "desert village", "oasis"] }),
  T({ id: "bazaar-town", ko: "바자르 교역 도시", era: "ancient", chipset: "desert_east", status: "ready",
    recipe: "create_map({tilesetId:\"desert_east\"}) → compose_desert_east_map({kind:\"bazaar\"})",
    keywords: ["바자르", "수크", "아라비아 도시", "아라비안 도시", "아라비아 시장", "아라비안 시장", "사막 도시", "사막 시장", "사막 장터", "bazaar", "souk"] }),
  T({ id: "caravan-stop", ko: "실크로드 대상 역참", era: "ancient", chipset: "desert_east", status: "ready",
    recipe: "create_map({tilesetId:\"desert_east\"}) → compose_desert_east_map({kind:\"caravanserai\"})",
    keywords: ["대상 숙소", "대상 마을", "대상 역참", "카라반", "캐러밴", "실크 로드", "실크로드", "비단길", "caravan"] }),
  T({ id: "pyramid-town", ko: "피라미드 아래 고대 이집트 마을", era: "ancient", chipset: "desert_east", status: "ready",
    recipe: "create_map({tilesetId:\"desert_east\"}) → compose_desert_east_map({kind:\"pyramid\"})",
    keywords: ["피라미드", "이집트", "파라오", "스핑크스", "pyramid", "egypt"] }),

  // ── 중세 서양(버들항) ──
  T({ id: "fishing-village", ko: "어촌", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"coast\", form:\"street\"})",
    keywords: ["어촌", "포구 마을", "바닷가 마을", "해안 마을", "갯마을", "fishing village"] }),
  T({ id: "mountain-village", ko: "산골 마을", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"river\", water:\"none\", terrain:\"highland\", form:\"scatter\", roofs:\"log\", forestType:\"conifer\"})",
    keywords: ["산골", "산촌", "산속 마을", "산비탈 마을", "고원 마을", "mountain village"] }),
  T({ id: "market-village", ko: "장터 마을", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"river\", form:\"plaza\"}) — 광장과 앵커 건물(강을 말하면 water:\"river\")",
    keywords: ["장터 마을", "장이 서는", "시장 마을", "교역 마을", "교역 도시", "market village", "market town"] }),
  T({ id: "mill-village", ko: "강가 방앗간 마을", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"river\", form:\"riverbank\"})",
    keywords: ["방앗간", "물레방아", "강가 마을", "강변 마을", "나루 마을", "river village", "riverside village", "mill village"] }),
  T({ id: "forest-village", ko: "숲속 마을", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"river\", water:\"none\", woods:\"dense\", form:\"scatter\", roofs:\"moss\", forestType:\"mixed\"})",
    keywords: ["숲속 마을", "숲 마을", "숲 빈터", "forest village"] }),
  T({ id: "farm-village", ko: "농촌", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"river\", form:\"scatter\", roofs:\"moss\"}) → stamp_object(kit:beodeul_city/bd-farm-barn·bd-farm-fenced-plot) 로 농가 덩이",
    keywords: ["농촌", "농가 마을", "농장 마을", "시골 마을", "밭 마을", "farm village", "farming village"] }),
  T({ id: "snow-village-beodeul", ko: "눈 덮인 중세 마을", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"snow\"}) — 북방·바이킹 낱말이면 snow_north(북방 마을)",
    keywords: ["겨울 마을", "눈 덮인 마을", "눈 덮인 중세 마을", "설원 마을"] }),
  T({ id: "swamp-village", ko: "늪 수상 마을", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"swamp\"})",
    keywords: ["늪 마을", "늪가 마을", "습지 마을", "수상 마을", "stilt village", "swamp village"] }),
  T({ id: "harbour-city", ko: "항구 도시", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({theme:\"city\", harbour:true, width:84})",
    keywords: ["항구 도시", "무역항", "port city", "harbor city", "harbour city"] }),
  T({ id: "walled-town", ko: "성벽 도시", era: "medieval", chipset: "beodeul_city", status: "partial",
    recipe: "author_beodeul_town({theme:\"river\", water:\"none\", form:\"street\", roofs:\"slate\"}) — 성벽은 그리지 말고 「성벽 그림은 아직 없다」고 말한다",
    keywords: ["성벽 도시", "성벽 마을", "성벽으로 둘러싼", "성곽 도시", "성곽 마을", "성 안 마을", "성채 도시", "요새 도시", "walled town", "walled city", "walled village"],
    gap: "버들항에 마을을 두르는 성벽·성문 그림이 없다", gapId: "beodeul-town-wall" }),
  T({ id: "frontier-fort-village", ko: "국경 요새 마을", era: "medieval", chipset: "beodeul_city", status: "partial",
    recipe: "author_beodeul_town({theme:\"river\", water:\"none\", terrain:\"terraces\", form:\"street\", roofs:\"slate\"}) — 성벽·망루는 그리지 말고 「성벽 그림은 아직 없다」고 말한다",
    keywords: ["국경 요새 마을", "국경 마을", "변경 요새 마을", "변경 마을", "요새 마을", "수비대 마을", "frontier fort", "frontier town"],
    gap: "버들항에 마을을 두르는 성벽·성문·망루 그림이 없다", gapId: "beodeul-town-wall" }),
  T({ id: "monastery-village", ko: "수도원 마을", era: "medieval", chipset: "beodeul_city", status: "partial",
    recipe: "author_beodeul_town({theme:\"river\", water:\"none\", form:\"scatter\", roofs:\"slate\"}) → 빈 마당에 stamp_object({objectId:\"kit:beodeul_city/bd-house-village-church\"})",
    keywords: ["수도원", "수도회", "교회 마을", "성당 마을", "abbey", "monastery"],
    gap: "수도원 회랑·종탑 단지는 없고 마을 교회 한 채만 있다" }),
  T({ id: "mining-town", ko: "광산촌", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({quarter:\"mining\", theme:\"river\", water:\"none\", terrain:\"terraces\", form:\"scatter\", roofs:\"log\", forestType:\"conifer\", houseCount:3, width:60, height:48}) → dress_village_quarter({mapId, quarter:\"mining\"}) — 다진 흙 마당 위에 갱구·권양탑·광재 더미·광차·용광로를 한 덩이로(마당·샛길은 도구가 깐다)",
    keywords: ["광산 마을", "광산촌", "광산 도시", "탄광 마을", "탄광촌", "광부 마을", "mining town", "mining village"] }),
  T({ id: "vineyard-village", ko: "포도원 마을", era: "medieval", chipset: "beodeul_city", status: "ready",
    recipe: "author_beodeul_town({quarter:\"vineyard\", theme:\"river\", water:\"none\", terrain:\"terraces\", form:\"scatter\", roofs:\"red\", forestType:\"broadleaf\", houseCount:4, width:64, height:48}) → dress_village_quarter({mapId, quarter:\"vineyard\"}) — 다진 흙 마당 위에 포도주 창고·포도밭 이랑·압착기·올리브(마당·샛길은 도구가 깐다)",
    keywords: ["포도원", "포도밭 마을", "와인 마을", "양조 마을", "올리브 마을", "vineyard", "wine village"] }),

  // ── 판타지 ──
  T({ id: "sky-island-village", ko: "하늘섬 마을", era: "fantasy", chipset: "sky_island", status: "ready",
    recipe: "create_map({tilesetId:\"sky_island\"}) → compose_sky_island_map({style:\"village\"})",
    keywords: ["하늘섬 마을", "공중섬 마을", "공중 마을", "구름 위 마을", "떠 있는 섬 마을", "떠 있는 마을", "하늘 마을", "floating village", "sky village"] }),
  T({ id: "pirate-harbour", ko: "해적 항구 마을", era: "fantasy", chipset: "pirate_isles", status: "ready",
    recipe: "create_map({tilesetId:\"pirate_isles\"}) → compose_pirate_isles_map({kind:\"harbor\"})",
    keywords: ["해적 항구", "해적 마을", "해적 소굴", "해적 도시", "pirate harbor", "pirate harbour", "pirate town", "pirate cove"] }),
  T({ id: "tropical-beach-village", ko: "열대 섬 해변 마을", era: "fantasy", chipset: "pirate_isles", status: "ready",
    recipe: "create_map({tilesetId:\"pirate_isles\"}) → compose_pirate_isles_map({kind:\"beach\"})",
    keywords: ["열대 섬 마을", "열대 마을", "야자 해변 마을", "야자 섬 마을", "남국 마을", "섬 해변 마을", "tropical village"] }),
  T({ id: "elf-forest-village", ko: "엘프 숲 마을", era: "fantasy", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 나무 위 집 그림이 없다. 대신 숲속 마을(forest-village)을 짓는다",
    keywords: ["엘프 숲 마을", "엘프 마을", "엘프 도시", "엘프 왕국", "요정 마을", "엘프", "elven", "elf"],
    gap: "나무 줄기 집·흔들다리(나무 위 마을) 그림이 없다", gapId: "elf-tree-kit", nearest: ["forest-village"] }),
  T({ id: "treetop-village", ko: "나무 위 마을", era: "fantasy", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 나무 위 집·흔들다리 그림이 없다. 대신 숲속 마을(forest-village)을 짓는다",
    keywords: ["나무 위 마을", "나무 위 집", "트리 하우스", "treetop", "tree house"],
    gap: "나무 줄기 집·흔들다리(나무 위 마을) 그림이 없다", gapId: "elf-tree-kit", nearest: ["forest-village"] }),
  T({ id: "dwarf-hold", ko: "드워프 산악 마을", era: "fantasy", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 바위 문·용광로 그림이 없다. 대신 산골 마을을 짓는다",
    keywords: ["드워프 산악 마을", "드워프 마을", "드워프 요새", "드워프 도시", "난쟁이 마을", "드워프", "dwarven", "dwarf"],
    gap: "드워프 바위 문·산속 요새 그림이 없다", gapId: "dwarf-kit", nearest: ["mountain-village"] }),
  T({ id: "wizard-village", ko: "마법사 마을(호그스미드풍)", era: "fantasy", chipset: "wizarding_world", status: "ready",
    recipe: "create_map({id:\"<new_map_id>\", tilesetId:\"wizarding_world\"}) → compose_wizarding_world_map({mapId:\"<new_map_id>\", style:\"hogsmeade_village\"})",
    keywords: ["마법사 마을", "마법사의 마을", "마법 마을", "호그스미드", "wizard village", "hogsmeade"] }),

  // ── 동아시아 옛날 ──
  T({ id: "joseon-village", ko: "조선 마을", era: "eastasia", chipset: "joseon_baram", status: "ready",
    recipe: "read_village_canvas_catalog({tilesetId:\"joseon_baram\"}) → lay_village_canvas({tilesetId:\"joseon_baram\", canvas:{…}}) 로 주제에 맞는 조선 마을(곡선 흙길·개울/다리·초가/기와집·논·숲)을 직접 설계한다(정적 스냅샷 joseon-v20-64x56 복붙은 명시 요청 시에만)",
    keywords: ["조선 마을", "조선 시대 마을", "조선 동네", "조선촌", "한옥 마을", "사극 마을", "바람의 나라 마을", "양반 마을", "초가 마을", "joseon village"] }),
  T({ id: "joseon-market", ko: "조선 장터 마을", era: "eastasia", chipset: "joseon_baram", status: "ready",
    recipe: "lay_village_canvas({tilesetId:\"joseon_baram\", canvas:{…}}) 로 장터 광장·좌판(jb-market_stall·_cloth·_pots)·주막·관아·큰길을 직접 설계한다(기존 맵에 좌판만 보태려면 dress_joseon_market({mapId}) 한 번)",
    keywords: ["조선 장터", "조선 시대 장터", "조선 시장", "조선 저자", "한옥 장터", "사극 장터", "양반 장터", "오일장", "저잣거리"] }),
  T({ id: "joseon-walled-city", ko: "조선·고구려 성곽 도시", era: "eastasia", chipset: "joseon_baram", status: "ready",
    recipe: "lay_village_canvas({tilesetId:\"joseon_baram\", canvas:{wallRings:[{style:\"fort\", gate:{kitId:\"jb-gungnae_gate_great_8\"}}], …}}) 로 성곽 도성을 직접 설계한다 — 사용자가 '국내성 그대로'를 명시할 때만 import_region_reference({id:\"gungnae-96x96\"})",
    keywords: ["국내성", "고구려 도성", "고구려 성", "고구려 도시", "조선 성곽", "조선 도성", "조선 읍성", "읍성", "도성 마을", "한양 도성"] }),
  T({ id: "castle-town-edo", ko: "일본 성하마을", era: "eastasia", chipset: "sengoku_edo", status: "ready",
    recipe: "create_map({tilesetId:\"sengoku_edo\"}) → compose_sengoku_edo_map({style:\"castle_town\"})",
    keywords: ["성하마을", "성하 마을", "조카마치", "전국 시대 마을", "전국 시대 도시", "사무라이 마을", "castle town"] }),
  T({ id: "edo-inn-street", ko: "에도 여관 거리", era: "eastasia", chipset: "sengoku_edo", status: "ready",
    recipe: "create_map({tilesetId:\"sengoku_edo\"}) → compose_sengoku_edo_map({style:\"inn_street\"})",
    keywords: ["에도 거리", "에도 시대 거리", "에도 마을", "에도 여관", "역참 마을", "숙장 마을", "가도 마을", "post town"] }),
  T({ id: "edo-farm-village", ko: "에도 농촌", era: "eastasia", chipset: "sengoku_edo", status: "ready",
    recipe: "create_map({tilesetId:\"sengoku_edo\"}) → compose_sengoku_edo_map({style:\"village\"})",
    keywords: ["일본 전통 마을", "일본 전통 농촌", "에도 농촌", "전국 농촌", "옛 일본 마을"] }),
  T({ id: "temple-gate-town", ko: "신사·절 문전 마을", era: "eastasia", chipset: "sengoku_edo", status: "ready",
    recipe: "create_map({tilesetId:\"sengoku_edo\"}) → compose_sengoku_edo_map({style:\"temple\"})",
    keywords: ["문전 마을", "몬젠마치", "옛 신사 마을", "전통 신사 마을", "절 앞 마을"] }),
  T({ id: "jiangnan-water-town", ko: "중국 강남 수향", era: "eastasia", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 중국풍 칩셋(무림)이 아직 번들에 없다",
    keywords: ["강남 수향", "수향 마을", "중국 옛 마을", "중국 전통 마을", "중국 마을", "중국 도시", "중국 수향", "water town"],
    gap: "무림(중국 무협) 칩셋이 번들에 없다(하네스 후보 단계)", gapId: "murim-kit", nearest: ["joseon-village"] }),
  T({ id: "murim-sect-gate", ko: "무림 문파 산문 마을", era: "eastasia", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 문파 산문·도장 그림이 아직 번들에 없다",
    keywords: ["문파 마을", "문파 산문", "산문 마을", "소림사", "무당파", "화산파"],
    gap: "무림(중국 무협) 칩셋이 번들에 없다(하네스 후보 단계)", gapId: "murim-kit", nearest: ["temple-gate-town"] }),
  T({ id: "murim-inn-town", ko: "무림 객잔 마을", era: "eastasia", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 무림 칩셋은 아직 번들에 굽지 않았다. 가장 가까운 것은 조선 마을(joseon-village)이지만 중국풍이 아니다",
    keywords: ["무림 객잔 마을", "무림 마을", "무협 마을", "객잔 마을", "무림", "무협", "강호", "wuxia"],
    gap: "무림(중국 무협) 칩셋이 번들에 없다(하네스 후보 단계)", gapId: "murim-kit", nearest: ["joseon-village"] }),

  // ── 근대·산업 ──
  T({ id: "steampunk-factory-town", ko: "스팀펑크 공장 도시", era: "industrial", chipset: "steampunk_city", status: "ready",
    recipe: "create_map({tilesetId:\"steampunk_city\"}) → compose_steampunk_city_map({style:\"industrial\"})",
    keywords: ["공장 도시", "공장 마을", "공장 지대", "산업 혁명 도시", "산업 도시", "공업 도시", "증기 도시", "증기 마을", "스팀펑크 마을", "스팀펑크 도시", "steampunk town", "steampunk city"] }),
  T({ id: "steampunk-street", ko: "빅토리아풍 증기 거리", era: "industrial", chipset: "steampunk_city", status: "ready",
    recipe: "create_map({tilesetId:\"steampunk_city\"}) → compose_steampunk_city_map({style:\"street\"})",
    keywords: ["빅토리아풍 거리", "빅토리아 시대 거리", "빅토리아풍 마을", "빅토리아풍 도시", "증기 거리", "스팀펑크 거리", "victorian street", "victorian town"] }),
  T({ id: "steampunk-dock", ko: "운하 부두 마을", era: "industrial", chipset: "steampunk_city", status: "ready",
    recipe: "create_map({tilesetId:\"steampunk_city\"}) → compose_steampunk_city_map({style:\"dock\"})",
    keywords: ["운하 부두", "운하 마을", "증기 항구", "증기 부두", "스팀펑크 항구", "스팀펑크 부두"] }),

  // ── 오늘날 ──
  T({ id: "jp-residential", ko: "일본 주택가", era: "today", chipset: "jp_city", status: "ready",
    recipe: "create_map({tilesetId:\"jp_city\", width:50, height:36}) → compose_jp_city_street({style:\"residential\"})",
    keywords: ["일본 주택가", "주택가", "동네 거리", "조용한 동네", "residential area", "residential street"] }),
  T({ id: "jp-shopping-street", ko: "상점가", era: "today", chipset: "jp_city", status: "ready",
    recipe: "create_map({tilesetId:\"jp_city\", width:50, height:36}) → compose_jp_city_street({style:\"shopping\"})",
    keywords: ["상점가", "상가 거리", "번화가", "쇼핑 거리", "편의점 거리", "shopping street"] }),
  T({ id: "jp-rice-village", ko: "시골 마을(다랑논)", era: "today", chipset: "jp_city", status: "ready",
    recipe: "create_map({tilesetId:\"jp_city\"}) → compose_jp_region({region:\"terraced_rice_village\"})",
    keywords: ["다랑논", "계단논", "논 마을", "일본 시골 마을", "일본 시골", "inaka", "rice village"] }),
  T({ id: "jp-fishing-harbour", ko: "어항 마을", era: "today", chipset: "jp_city", status: "ready",
    recipe: "create_map({tilesetId:\"jp_city\"}) → compose_jp_region({region:\"fishing_harbor_market\"})",
    keywords: ["어항", "수산 시장", "일본 어촌", "일본 항구 마을", "fishing harbor", "fishing harbour"] }),
  T({ id: "jp-onsen-town", ko: "온천 마을", era: "today", chipset: "jp_city", status: "ready",
    recipe: "create_map({tilesetId:\"jp_city\"}) → compose_jp_region({region:\"onsen_ryokan_town\"})",
    keywords: ["온천 마을", "온천 거리", "온천가", "료칸 거리", "onsen"] }),
  T({ id: "seaside-resort", ko: "해안 관광지", era: "today", chipset: "jp_city", status: "ready",
    recipe: "create_map({tilesetId:\"jp_city\"}) → compose_jp_region({region:\"coastal_seaside_road\"})",
    keywords: ["해안 관광지", "해안 도로", "해안 휴양지", "해변 관광", "해변 휴양", "해변 마을", "바닷가 관광", "휴양지", "seaside resort", "seaside town"] }),
  T({ id: "new-town-danchi", ko: "신도시 아파트 단지", era: "today", chipset: "jp_city", status: "ready",
    recipe: "create_map({tilesetId:\"jp_city\"}) → compose_jp_region({region:\"danchi_complex\"})",
    keywords: ["신도시", "아파트 단지", "단치", "주공 아파트", "new town", "housing estate"] }),
  T({ id: "university-town", ko: "대학가", era: "today", chipset: "jp_city", status: "ready",
    recipe: "create_map({tilesetId:\"jp_city\"}) → compose_jp_region({region:\"university_avenue\"}) — 교정 안이면 modern_campus 의 compose_campus_grounds({style:\"university\"})",
    keywords: ["대학가", "대학 거리", "대학 앞 거리", "대학 동네", "college town", "university avenue", "university town"] }),
  T({ id: "tokyo-downtown", ko: "도쿄풍 도심 거리", era: "today", chipset: "modern_city", status: "ready",
    recipe: "create_map({tilesetId:\"modern_city\", width:60, height:48}) → compose_modern_city_street({shops:[…]})",
    keywords: ["도쿄", "빌딩 숲", "오피스 거리", "tokyo"] }),
  T({ id: "korea-neighbourhood", ko: "한국 동네(빌라·골목)", era: "today", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 한국 동네 칩셋이 없다. 가장 가까운 것은 일본 주택가(jp-residential)지만 집 모양이 일본식이다",
    keywords: ["한국 동네", "한국 마을", "한국 골목", "한국 주택가", "서울 동네", "서울 골목", "빌라촌", "빌라 골목", "달동네", "korean town", "korean neighborhood", "korean neighbourhood"],
    gap: "한국 동네(빌라·골목 상가) 칩셋이 없다", gapId: "korea-today-kit", nearest: ["jp-residential"] }),
  T({ id: "korea-countryside", ko: "한국 시골 마을(오늘날)", era: "today", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 한국 시골(슬레이트 지붕 농가·비닐하우스·마을회관) 그림이 없다. 옛 한국 마을이면 조선 마을(joseon-village)",
    keywords: ["한국 시골 마을", "한국 시골", "한국 농촌 마을", "한국 농촌", "우리 시골", "마을 회관", "비닐하우스 마을"],
    gap: "한국 동네(빌라·골목 상가)·시골 칩셋이 없다", gapId: "korea-today-kit", nearest: ["joseon-village", "jp-rice-village"] }),
  T({ id: "american-small-town", ko: "미국 소도시", era: "today", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 미국 소도시 칩셋이 없다. 가장 가까운 것은 도쿄풍 도심(tokyo-downtown)",
    keywords: ["미국 소도시", "미국 마을", "미국 시골", "미국 교외", "아메리칸 타운", "아메리칸 마을", "교외 주택가", "american town", "american suburb", "small town america"],
    gap: "미국 소도시(목조 2층집·앞마당·식당) 칩셋이 없다", gapId: "american-town-kit", nearest: ["tokyo-downtown"] }),

  // ── 미래·SF ──
  T({ id: "cyberpunk-street", ko: "사이버펑크 네온 시티", era: "future", chipset: "cyberpunk_city", status: "ready",
    recipe: "create_map({tilesetId:\"cyberpunk_city\", width:52, height:38}) → compose_cyberpunk_city_map({style:\"neon_avenue\"})",
    keywords: ["사이버펑크", "네온 거리", "네온 도시", "네온 마을", "네온 골목", "네온 시티", "네온 야시장", "구룡 성채", "구룡 뒷골목", "메가코프", "미래 도시", "미래 거리", "미래 마을", "cyberpunk", "neon street", "neon city", "neon avenue"] }),
  T({ id: "moon-colony", ko: "달·행성 정착지", era: "future", chipset: "sf_station", status: "ready",
    recipe: "create_map({tilesetId:\"sf_station\", width:38, height:20}) → compose_sf_station_map({kind:\"moonbase\"}) — 더 크면 아래 띠가 빈 월면으로 남는다(적대 검수)",
    keywords: ["달 정착지", "달 기지", "달 콜로니", "화성 정착지", "화성 기지", "화성 콜로니", "행성 정착지", "행성 기지", "우주 정착지", "우주 식민지", "우주 기지", "우주 콜로니", "콜로니", "space colony", "moon base", "mars colony"] }),
  T({ id: "station-habitat", ko: "우주 정거장 거주구", era: "future", chipset: "sf_station", status: "ready",
    recipe: "create_map({tilesetId:\"sf_station\", width:44, height:32}) → compose_sf_station_map({kind:\"station\"})",
    keywords: ["우주 정거장", "거주구", "우주 도시", "space station"] }),
  T({ id: "undersea-dome", ko: "해저 돔 도시", era: "future", chipset: null, status: "needs-art",
    recipe: "그 종류로는 짓지 않는다 — 해저 돔 그림이 없다. 가장 가까운 것은 우주 정거장 거주구(station-habitat)",
    keywords: ["해저 돔", "해저 도시", "해저 마을", "해저 기지", "바다 밑 도시", "바다 밑 마을", "수중 도시", "underwater city", "underwater dome", "undersea"],
    gap: "해저 돔(유리 돔·산호 바닥·잠수정 부두) 칩셋이 없다", gapId: "underwater-kit", nearest: ["station-habitat"] }),
  T({ id: "post-apocalypse", ko: "포스트아포칼립스 폐허 마을", era: "future", chipset: "wasteland_ruins", status: "ready",
    recipe: "create_map({tilesetId:\"wasteland_ruins\", width:48, height:36}) → compose_wasteland_map({kind:\"settlement\"}) — 갈라진 큰길·무너진 건물 줄·콘크리트 담 거주지(판잣집·모닥불 광장·고물 장터·급수탑)·폐차장(시드마다 거주지가 큰길 동/서)",
    keywords: ["포스트아포칼립스", "아포칼립스", "종말 이후 마을", "종말 후 마을", "종말 마을", "종말 도시", "핵 전쟁 이후", "핵 전쟁 후", "폐허 마을", "생존자 마을", "생존자 정착지", "생존자 거주지", "생존자 캠프", "post-apocalyp", "post apocalyp", "postapocalyp"] }),
  T({ id: "ruined-city", ko: "좀비 폐허 도시", era: "future", chipset: "wasteland_ruins", status: "ready",
    recipe: "create_map({tilesetId:\"wasteland_ruins\", width:50, height:38}) → compose_wasteland_map({kind:\"ruined-city\"}) — 바둑판 도로, 블록마다 쓰임이 다르다(빈 건물 줄·잔해 벌판·풀숲에 묻힌 터·생존자 야영·폐차장), 갓길에 녹슨 차",
    keywords: ["폐허 도시", "폐허 거리", "좀비 마을", "좀비 도시", "좀비 거리", "버려진 도시", "ruined city", "zombie town", "zombie city"] }),
  T({ id: "wasteland-settlement", ko: "황무지 판잣집 정착촌", era: "future", chipset: "wasteland_ruins", status: "ready",
    recipe: "create_map({tilesetId:\"wasteland_ruins\", width:44, height:34}) → compose_wasteland_map({kind:\"shanty\"}) — 흙먼지 땅·옛 도로 한 줄기 아래로 울 없이 흩어진 판잣집 무리, 가운데 고물 장터(급수탑·모닥불·노점), 가장자리 고철 둔덕",
    keywords: ["황무지 마을", "황무지 정착지", "황무지 정착촌", "판잣집 마을", "판잣집 촌", "판잣집 정착촌", "판잣집 정착지", "고철 마을", "wasteland", "shanty town"] }),

  // ── 북방 ──
  T({ id: "viking-village", ko: "북방 바이킹 마을", era: "medieval", chipset: "snow_north", status: "partial",
    recipe: "compose_snow_north_map({style:\"village\", newMap:{name}}) → dress_village_quarter({mapId, quarter:\"viking\"}) — 룬석·방패 걸이·오로라 깃발을 광장 둘레에",
    gap: "롱십(용머리 배)·용머리 회관 그림이 없어 바이킹 표지는 룬석·방패 걸이·깃발뿐이다 — 답에서 이를 말한다", gapId: "viking-kit",
    keywords: ["바이킹", "노르딕", "북방 마을", "북쪽 마을", "툰드라 마을", "viking", "nordic village"] }),
  T({ id: "frozen-lake-village", ko: "얼음 호수 낚시 마을", era: "medieval", chipset: "snow_north", status: "ready",
    recipe: "create_map({tilesetId:\"snow_north\"}) → compose_snow_north_map({style:\"lake\"})",
    keywords: ["얼어붙은 호수", "얼음 낚시", "빙판 호수 마을", "frozen lake"] }),
  T({ id: "winter-market", ko: "북방 겨울 장터", era: "medieval", chipset: "snow_north", status: "ready",
    recipe: "create_map({tilesetId:\"snow_north\"}) → compose_snow_north_map({style:\"market\"})",
    keywords: ["겨울 장터", "겨울 시장", "북방 장터", "winter market"] }),
];

const stripSpaces = (s: string): string => s.replaceAll(" ", "").replaceAll("\t", "").replaceAll("\n", "");

/** 마을·도시 종류를 말한 문장인가 — 가장 길게 맞은 키워드 종류. 없으면 null. */
export function matchVillageType(text: string | undefined): VillageType | null {
  if (!text) return null;
  const low = text.toLowerCase();
  const compact = stripSpaces(low);
  let best: VillageType | null = null;
  let bestScore = 0;
  for (const type of VILLAGE_TYPES) {
    let hitLen = 0;
    if (low.includes(type.id)) hitLen = Math.max(hitLen, type.id.length);
    for (const kw of type.keywords) {
      const k = kw.toLowerCase();
      const kc = stripSpaces(k);
      if (low.includes(k) || (kc.length >= 2 && compact.includes(kc))) {
        hitLen = Math.max(hitLen, k.length);
      }
    }
    if (!hitLen) continue;
    // 시대·세계 낱말(조선·엘프·사이버펑크…)이 일반 낱말(숲 마을·시골 마을)보다 이긴다 — 버들항이 아닌 종류에 가산점.
    const score = hitLen + (type.chipset === "beodeul_city" ? 0 : 3);
    if (score > bestScore) { best = type; bestScore = score; }
  }
  return best;
}

export function villageTypeById(id: string): VillageType | undefined {
  return VILLAGE_TYPES.find((type) => type.id === id);
}

/** 문장 검색 — query 낱말이 이름·id·키워드에 닿는 종류(맞은 종류가 맨 앞). */
export function searchVillageTypes(query: string, limit = 8): VillageType[] {
  const hit = matchVillageType(query);
  const q = query.toLowerCase();
  const tokens = q.replaceAll(",", " ").replaceAll("·", " ").split(" ").map((t) => t.trim()).filter((t) => t.length >= 2);
  const scored = VILLAGE_TYPES.map((type) => ({
    type,
    score: (type === hit ? 100 : 0) + tokens.filter((t) =>
      type.ko.toLowerCase().includes(t) || type.id.includes(t) || type.keywords.some((kw) => kw.toLowerCase().includes(t)),
    ).length,
  }))
    .filter((row) => row.score > 0).sort((a, b) => b.score - a.score);
  return scored.slice(0, limit).map((row) => row.type);
}

/** 그림 묶음 → 그 그림이 풀어 줄 종류(needs-art + partial). 많이 푸는 순. */
export function rankArtGaps(): { gapId: string; label: string; unlocks: string[] }[] {
  const byGap = new Map<string, string[]>();
  for (const type of VILLAGE_TYPES) if (type.gapId) byGap.set(type.gapId, [...(byGap.get(type.gapId) ?? []), type.ko]);
  return [...byGap.entries()].map(([gapId, unlocks]) => ({ gapId, label: ART_GAPS[gapId] ?? gapId, unlocks }))
    .sort((a, b) => b.unlocks.length - a.unlocks.length);
}

function nearestText(type: VillageType): string {
  const near = (type.nearest ?? []).map(villageTypeById).filter((t): t is VillageType => !!t);
  return near.map((t) => `${t.ko}(${t.recipe})`).join(" / ");
}

/** 의도 노트 한 덩이 — 맞은 종류의 칩셋·시공 순서·빠진 그림. */
export function formatVillageTypeNote(type: VillageType): string {
  const head = `[마을 종류 — ${type.ko} · ${VILLAGE_ERA_LABEL[type.era]}] find_village_type 표에서 이 요청에 맞는 종류다.`;
  if (type.status === "needs-art") {
    if (!type.nearest?.length) {
      return [
        head,
        `이 종류는 그림이 없다: ${type.gap}. 가까운 대안도 없다 — 이 요청으로는 맵을 만들지도 바꾸지도 않는다(create_map·시공 도구를 부르지 않는다). 다른 칩셋 타일·평면 선·잔해 흩뿌리기로 흉내 내지 않는다.`,
        `답의 첫 문장에 「${type.ko}은(는) 필요한 그림이 아직 없다 — ${type.gap}」라고 말하고, find_village_type 으로 같은 시대에서 지금 지을 수 있는 종류 2~3개를 이름만 알려 준 뒤 끝낸다.`,
      ].join("\n");
    }
    return [
      head,
      `이 종류는 그림이 없다: ${type.gap}. ${type.ko}을(를) 다른 칩셋 타일·평면 선·잔해 흩뿌리기로 흉내 내지 않는다.`,
      `대신 가장 가까운 종류를 그 종류의 이름으로 짓는다(맵 이름에 「${type.ko}」를 쓰지 않는다): ${nearestText(type)}.`,
      "대안 시공 도구에 seed 를 1 이상 아무 수로 준다 — 그 대안 종류를 직접 요청한 맵과 똑같은 그림이 되지 않게.",
      `답의 첫 문장에 「${type.ko}은(는) 필요한 그림이 아직 없다 — ${type.gap}. 그래서 가장 가까운 ○○를 지었다」고 분명히 말한다.`,
    ].join("\n");
  }
  const lines = [head, `칩셋 ${type.chipset} · 시공: ${type.recipe}.`];
  if (type.status === "partial") lines.push(`빠진 그림: ${type.gap} — 그 부분을 다른 타일로 흉내 내지 말고 지은 뒤 답에서 「${type.gap}」라고 말한다.`);
  lines.push("요청이 말한 나머지 선택(크기·지붕·물·숲)은 그 도구 설명을 따르고, 말하지 않은 선택과 seed 는 보내지 않는다.");
  return lines.join("\n");
}
