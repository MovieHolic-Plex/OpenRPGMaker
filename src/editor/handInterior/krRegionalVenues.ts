// 한국 지역 도시(지방 읍내·부산 항구·산복도로) 전용 비사각형 실내 13종 — 2026-11-30 적대적 VQA 실내 실장.
// 모든 평면은 L자형·ㅗ자형·계단형이며, 입구 방(entrance)이 남쪽 줄에서 가장 길어 link_modern_city_interior 남쪽 출입구 불변식을 100% 만족한다.
import { F, W, facility, room as R, type FacilityVenue } from "./facilityKit";

export const KR_REGIONAL_FACILITIES: readonly FacilityVenue[] = [
  // 1. 농협·하나로마트 — 금융 창구·ATM 홀 + 조합원 상담 금고실 + 하나로마트 농수산 매장 + 쌀·비료 창고
  facility({
    cat: "공공시설", p: "mc_kr_nonghyup", map: "kr-nonghyup", ko: "농협·하나로마트",
    aliases: ["농협", "하나로마트", "단위농협", "지역농협"],
    shape: "L자형", entrance: "nh-bank", hall: false, plainDoorways: true,
    rows: [["nh-mart", "nh-storage", "~"], ["nh-bank", "nh-counsel"]],
    open: [["nh-mart", "nh-bank"], ["nh-bank", "nh-counsel"]],
    rooms: [
      R("nh-mart", 18, 9, F.vinyl, W.store, {
        hang: ["mart-sale-banner", "m:wall-clock", "m:ac-wall"],
        at: [
          ["mart-rice-pallet", 1, 2], ["mart-rice-pallet", 4, 2], ["mart-meat-showcase", 9, 2], ["mart-drink-open", 14, 2],
          ["mart-veg-pyramid", 2, 5], ["mart-fruit-apple", 8, 5], ["mart-gondola-ramen", 13, 5],
          ["mart-checkout-lane", 13, 7],
        ],
      }),
      R("nh-storage", 10, 8, F.conc, W.metal, {
        hang: ["m:notice-board"],
        at: [
          ["m:rack", 1, 2], ["m:rack", 4, 2], ["m:rack", 7, 2],
          ["mart-rice-pallet", 1, 5], ["mart-rice-pallet", 5, 5], ["m:pallet", 8, 6],
        ],
      }),
      R("nh-bank", 18, 11, F.stone, W.office, {
        hang: ["m:wall-clock", "m:notice-board", "m:ac-wall"],
        at: [
          ["office-water-cooler", 0, 2], ["pub-atm", 14, 2], ["konbini-atm", 16, 2],
          ["pub-service-window", 2, 3], ["pub-service-window", 8, 3],
          ["pub-ticket-dispenser", 13, 4],
          ["hosp-wait-row-s", 1, 7], ["hosp-wait-row-s", 13, 7],
        ],
      }),
      R("nh-counsel", 13, 9, F.carpet, W.office, {
        hang: ["m:art-frame", "m:wall-clock"],
        at: [
          ["pub-vault-door", 1, 2], ["m:filing", 5, 2], ["m:coffee-station", 10, 2],
          ["m:desk-pc", 1, 5], ["m:chair-office-s", 1, 6], ["lounge-sofa-cream", 8, 6],
        ],
      }),
    ],
  }),

  // 2. 읍사무소·군청 민원실 — 종합민원실 + 복지상담실 + 군정 대회의실 + 지적도 문서고
  facility({
    cat: "공공시설", p: "mc_kr_guncheong", map: "kr-guncheong", ko: "군청·읍사무소",
    aliases: ["군청", "읍사무소", "면사무소", "행정복지센터"],
    shape: "ㅗ자형", entrance: "gc-civil", hall: false, plainDoorways: true,
    rows: [["~", "gc-council", "~"], ["gc-welfare", "gc-civil", "gc-archive"]],
    open: [["gc-welfare", "gc-civil"]],
    rooms: [
      R("gc-council", 18, 9, F.carpet, W.office, {
        hang: ["m:whiteboard", "m:wall-clock", "m:window-blind"],
        at: [
          ["council-trophy-case", 1, 2], ["m:shelf-office", 15, 2],
          ["lecture-podium", 2, 4], ["jumbo-council-oval-table", 7, 4],
        ],
      }),
      R("gc-welfare", 11, 9, F.carpet, W.office, {
        hang: ["m:notice-board", "m:wall-clock"],
        at: [
          ["m:filing", 1, 2], ["m:shelf-office", 4, 2], ["office-water-cooler", 9, 2],
          ["lounge-sofa-cream", 6, 6],
        ],
        pair: [["m:desk-pc", "m:chair-office-s", 1, 4, 2, 1, 4, 2, "s"]],
      }),
      R("gc-civil", 18, 11, F.stone, W.lobby, {
        hang: ["hosp-number-display", "m:wall-clock", "m:notice-board"],
        at: [
          ["dept-directory-kiosk", 1, 2], ["office-copier", 14, 2], ["pub-atm", 16, 2],
          ["pub-service-window", 2, 3], ["pub-service-window", 10, 3],
          ["pub-ticket-dispenser", 8, 4],
          ["hosp-wait-row-s", 1, 7], ["hosp-wait-row-s", 13, 7],
        ],
      }),
      R("gc-archive", 10, 8, F.vinyl, W.office, {
        hang: ["m:wall-clock"],
        at: [
          ["library-shelf", 1, 2], ["library-shelf", 5, 2],
          ["library-shelf", 1, 5], ["pub-mail-sort", 5, 5],
        ],
      }),
    ],
  }),

  // 3. 읍내 여관·모텔 — 안내 프런트 + 한실 온돌방 + 침대 객실 + 공동 세면·세탁실
  facility({
    cat: "숙박시설", p: "mc_kr_yeogwan", map: "kr-yeogwan", ko: "읍내 여관",
    aliases: ["여관", "여인숙", "장급여관", "지방모텔"],
    shape: "계단형", entrance: "yg-front", hall: false, plainDoorways: true,
    rows: [["yg-ondol", "yg-bed", "~"], ["~", "yg-front", "yg-bath"]],
    open: [["yg-ondol", "yg-front"], ["yg-bed", "yg-front"]],
    rooms: [
      R("yg-ondol", 11, 9, F.oak, W.home, {
        hang: ["m:window-curtain", "home-wall-ac"],
        at: [
          ["mc-ogv2-tv-console", 1, 2], ["mc-ogv2-fridge-home", 7, 2],
          ["home-futon", 1, 4], ["home-futon", 7, 4],
          ["home-chabudai", 4, 6],
        ],
      }),
      R("yg-bed", 11, 8, F.carpet, W.home, {
        hang: ["m:window-curtain", "m:art-frame"],
        at: [
          ["mc-ogv2-wardrobe-mirror", 0, 2], ["mc-ogv2-tv-console", 6, 2],
          ["hotel-king-bed", 2, 4], ["m:coffee-table", 7, 5],
        ],
      }),
      R("yg-front", 14, 10, F.stone, W.lobby, {
        hang: ["hotel-key-rack", "m:wall-clock", "m:notice-board"],
        at: [
          ["kr-jjimjil-shoe-lockers", 1, 2], ["office-water-cooler", 11, 2], ["subway-vending-machine", 12, 2],
          ["hotel-bell-desk", 1, 5], ["lounge-sofa-cream", 10, 6],
          ["home-genkan-shoes", 1, 8],
        ],
      }),
      R("yg-bath", 9, 8, F.small, W.tile, {
        hang: ["m:wall-clock"],
        at: [
          ["home-vanity-sink", 1, 2], ["svc-washer-row", 5, 2],
          ["home-ofuro", 1, 5], ["home-drying-rack", 6, 5],
        ],
      }),
    ],
  }),

  // 4. 옛날 다방 — 레트로 카운터·가죽 부스석 홀 + 단골 사랑방 + 쌍화차 주방
  facility({
    cat: "음식점", p: "mc_kr_dabang", map: "kr-dabang", ko: "옛날 다방",
    aliases: ["다방", "약속다방", "읍내다방", "레트로다방"],
    shape: "L자형", entrance: "db-hall", hall: false, plainDoorways: true,
    rows: [["db-kitchen", "~"], ["db-hall", "db-alcove"]],
    open: [["db-kitchen", "db-hall"], ["db-hall", "db-alcove"]],
    rooms: [
      R("db-kitchen", 12, 8, F.small, W.tile, {
        hang: ["m:wall-clock"],
        at: [
          ["mc-ogv2-kitchen-compact", 1, 2], ["m:fridge", 5, 2], ["clinic-herb-cabinet", 7, 2], ["m:coffee-station", 10, 2],
          ["kr-bunsik-counter", 2, 5],
        ],
      }),
      R("db-hall", 16, 11, F.dark, W.brick, {
        hang: ["m:art-frame", "m:menu-board", "m:wall-clock"],
        at: [
          ["m:tv-stand", 12, 2],
          ["mc-ogv2-cafe-espresso-bar", 1, 3], ["m:pastry-case", 5, 3],
          ["restaurant-booth-set", 1, 6], ["restaurant-booth-set", 11, 6],
          ["m:plant-tall", 0, 9],
        ],
      }),
      R("db-alcove", 10, 8, F.carpet, W.home, {
        hang: ["m:art-frame", "m:window-curtain"],
        at: [
          ["m:magazine", 1, 2], ["m:plant-tall", 8, 2],
          ["m:sofa", 2, 4], ["m:coffee-table", 3, 5], ["lounge-sofa-cream", 6, 5],
        ],
      }),
    ],
  }),

  // 5. 장터 국밥집 — 가마솥 오픈 주방 + 평상 좌식방 + 국밥 홀 + 깍두기 셀프바
  facility({
    cat: "음식점", p: "mc_kr_gukbap", map: "kr-gukbap", ko: "장터 국밥집",
    aliases: ["돼지국밥집", "소머리국밥", "장터국밥", "순대국밥집"],
    shape: "L자형", entrance: "gb-hall", hall: false, plainDoorways: true,
    rows: [["gb-cauldron", "gb-ondol", "~"], ["gb-hall", "gb-self"]],
    open: [["gb-cauldron", "gb-hall"], ["gb-ondol", "gb-hall"], ["gb-hall", "gb-self"]],
    rooms: [
      R("gb-cauldron", 11, 8, F.small, W.tile, {
        hang: ["m:menu-board"],
        at: [
          ["mc-ogv2-kitchen-compact", 1, 2], ["mc-ogv2-konbini-hot-oden", 5, 2], ["kr-bbq-meat-fridge", 7, 2],
          ["kr-bunsik-counter", 3, 5],
        ],
      }),
      R("gb-ondol", 11, 8, F.oak, W.home, {
        hang: ["home-wall-ac", "m:wall-clock"],
        at: [
          ["izakaya-zashiki", 1, 4], ["izakaya-zashiki", 6, 4],
        ],
      }),
      R("gb-hall", 18, 11, F.conc, W.store, {
        hang: ["m:menu-board", "m:tv-wall", "m:menu-board"],
        at: [
          ["kr-soju-fridge-dual", 1, 2], ["kr-soju-fridge-dual", 14, 2],
          ["kr-bunsik-counter", 6, 3],
          ["kr-gukbap-table", 2, 6], ["kr-gukbap-table", 13, 6],
          ["kr-gukbap-table", 2, 8], ["kr-gukbap-table", 13, 8],
        ],
      }),
      R("gb-self", 10, 8, F.vinyl, W.store, {
        hang: ["m:wall-clock"],
        at: [
          ["kr-kimbap-self-bar", 1, 2], ["office-water-cooler", 6, 2],
          ["m:counter-register", 2, 5],
        ],
      }),
    ],
  }),

  // 6. 종묘·농약사 — 모종·씨앗·농기구 매장 + 작물보호제 상담실 + 비료·상토 창고
  facility({
    cat: "상점", p: "mc_kr_seedshop", map: "kr-seedshop", ko: "종묘·농약사",
    aliases: ["종묘사", "농약사", "농자재마트", "종묘농약"],
    shape: "계단형", entrance: "sd-shop", hall: false, plainDoorways: true,
    rows: [["~", "sd-yard"], ["sd-shop", "sd-chem"]],
    open: [["sd-shop", "sd-chem"]],
    rooms: [
      R("sd-yard", 12, 8, F.conc, W.metal, {
        hang: ["m:notice-board"],
        at: [
          ["m:rack", 1, 2], ["m:rack", 5, 2], ["m:rack", 9, 2],
          ["mart-rice-pallet", 1, 5], ["mart-rice-pallet", 5, 5], ["m:pallet", 9, 5],
        ],
      }),
      R("sd-shop", 16, 10, F.conc, W.store, {
        hang: ["m:notice-board", "m:wall-clock"],
        at: [
          ["shop-peg-wall", 1, 2], ["shop-peg-wall", 4, 2], ["shop-flower-cooler", 12, 2],
          ["mart-flower-buckets", 1, 5], ["mart-flower-buckets", 2, 5], ["mart-veg-pyramid", 11, 5],
          ["m:counter-register", 1, 7], ["mart-rice-pallet", 12, 7],
        ],
      }),
      R("sd-chem", 10, 8, F.small, W.tile, {
        hang: ["m:wall-clock"],
        at: [
          ["clinic-pharmacy-shelf", 1, 2], ["clinic-pharmacy-shelf", 5, 2],
          ["mart-scale-station", 1, 5], ["m:desk-pc", 5, 5], ["m:chair-office-s", 5, 6],
        ],
      }),
    ],
  }),

  // 7. 읍내 이용원 — 이발 의자 3열 + 세발·스팀타월 코너 + 바둑·신문 대기석
  facility({
    cat: "기타 시설", p: "mc_kr_barber", map: "kr-barber", ko: "읍내 이용원",
    aliases: ["이발소", "이용원", "이발관"],
    shape: "L자형", entrance: "bb-chairs", hall: false, plainDoorways: true,
    rows: [["bb-wash", "~"], ["bb-chairs", "bb-wait"]],
    open: [["bb-wash", "bb-chairs"], ["bb-chairs", "bb-wait"]],
    rooms: [
      R("bb-wash", 10, 7, F.small, W.tile, {
        hang: ["m:wall-clock"],
        at: [
          ["home-vanity-sink", 1, 2], ["m:washbasin", 5, 2],
          ["svc-salon-basin", 2, 4], ["home-drying-rack", 6, 5],
        ],
      }),
      R("bb-chairs", 15, 10, F.small, W.tile, {
        hang: ["m:menu-board", "m:wall-clock"],
        at: [
          ["svc-salon-mirror", 1, 2], ["svc-barber-chair", 1, 3],
          ["svc-salon-mirror", 5, 2], ["svc-barber-chair", 5, 3],
          ["svc-salon-mirror", 10, 2], ["svc-barber-chair", 10, 3],
          ["m:counter-register", 1, 7],
        ],
      }),
      R("bb-wait", 10, 8, F.oak, W.home, {
        hang: ["m:art-frame", "m:tv-wall"],
        at: [
          ["m:magazine", 1, 2], ["office-water-cooler", 7, 2],
          ["lounge-sofa-cream", 2, 5], ["m:coffee-table", 5, 5],
        ],
      }),
    ],
  }),

  // 8. 수산시장·활어 공판장 — 활어 수조 난전 홀 + 새벽 경매 위판장 + 제빙·냉동 창고 + 안쪽 초장집
  facility({
    cat: "상점", p: "mc_kr_fishmarket", map: "kr-fishmarket", ko: "수산시장·활어 공판장",
    aliases: ["수산시장", "자갈치시장", "어시장", "활어공판장", "회센터"],
    shape: "ㅗ자형", entrance: "fm-hall", hall: false, plainDoorways: true,
    rows: [["~", "fm-chojang", "~"], ["fm-auction", "fm-hall", "fm-ice"]],
    open: [["fm-chojang", "fm-hall"], ["fm-auction", "fm-hall"], ["fm-hall", "fm-ice"]],
    rooms: [
      R("fm-chojang", 20, 9, F.oak, W.store, {
        hang: ["m:menu-board", "m:tv-wall", "m:ac-wall"],
        at: [
          ["kr-soju-fridge-dual", 1, 2], ["food-sushi-case", 7, 2], ["kr-soju-fridge-dual", 16, 2],
          ["kr-pocha-table-set", 2, 5], ["kr-pocha-table-set", 9, 5], ["kr-pocha-table-set", 15, 5],
        ],
      }),
      R("fm-auction", 12, 9, F.conc, W.metal, {
        hang: ["m:wall-clock", "m:notice-board"],
        at: [
          ["mart-fish-ice", 1, 2], ["mart-fish-ice", 7, 2],
          ["lecture-podium", 5, 5],
          ["m:pallet", 1, 6], ["m:basket-stack", 2, 6], ["m:pallet", 9, 6], ["m:basket-stack", 10, 6],
        ],
      }),
      R("fm-hall", 20, 12, F.conc, W.tile, {
        hang: ["mart-sale-banner", "m:wall-clock", "mart-sale-banner"],
        at: [
          ["mart-fish-ice", 1, 2], ["mart-scale-station", 5, 2], ["mart-scale-station", 13, 2], ["mart-fish-ice", 15, 2],
          ["jumbo-mart-seafood-island", 1, 4], ["jumbo-mart-seafood-island", 13, 4],
          ["mart-sashimi-case", 1, 8], ["mart-sashimi-case", 16, 8],
        ],
      }),
      R("fm-ice", 11, 9, F.small, W.metal, {
        hang: ["m:wall-clock"],
        at: [
          ["mart-cold-case", 1, 2], ["m:freezer", 5, 2], ["mart-freezer-dumpling", 7, 2],
          ["m:pallet", 2, 6], ["m:pallet", 7, 6],
        ],
      }),
    ],
  }),

  // 9. 바닷가 활어횟집 — 바다 전망 홀 + 입구 수족관·계산대 + 좌식 단체방 + 회 조리 주방
  facility({
    cat: "음식점", p: "mc_kr_hoehouse", map: "kr-hoehouse", ko: "바닷가 활어횟집",
    aliases: ["횟집", "활어횟집", "수변횟집", "대게횟집"],
    shape: "L자형", entrance: "hh-hall", hall: false, plainDoorways: true,
    rows: [["hh-room", "hh-kitchen", "~"], ["hh-hall", "hh-tank"]],
    open: [["hh-room", "hh-hall"], ["hh-hall", "hh-tank"]],
    rooms: [
      R("hh-room", 12, 9, F.oak, W.home, {
        hang: ["m:window-city", "m:window-city", "home-wall-ac"],
        at: [
          ["izakaya-zashiki", 2, 4], ["izakaya-zashiki", 7, 4],
        ],
      }),
      R("hh-kitchen", 10, 8, F.small, W.tile, {
        hang: ["m:wall-clock"],
        at: [
          ["mc-ogv2-kitchen-compact", 1, 2], ["kr-bbq-meat-fridge", 6, 2],
          ["rest-omakase-counter", 2, 5],
        ],
      }),
      R("hh-hall", 18, 11, F.oak, W.store, {
        hang: ["m:window-city", "m:menu-board", "m:window-city"],
        at: [
          ["food-sushi-case", 2, 2], ["kr-soju-fridge-dual", 14, 2],
          ["kr-bbq-table-4", 2, 5], ["kr-bbq-table-4", 13, 5],
          ["restaurant-table-4p", 2, 8], ["restaurant-table-4p", 13, 8],
        ],
      }),
      R("hh-tank", 10, 8, F.small, W.tile, {
        hang: ["m:menu-board"],
        at: [
          ["mart-fish-ice", 1, 2], ["mart-sashimi-case", 5, 2],
          ["pcb3-counter-pos", 2, 5],
        ],
      }),
    ],
  }),

  // 10. 항구 건어물·젓갈 도매상 — 멸치·오징어·젓갈 매장 + 선물세트 포장실 + 저온 저장고
  facility({
    cat: "상점", p: "mc_kr_driedfish", map: "kr-driedfish", ko: "항구 건어물 도매상",
    aliases: ["건어물상", "건어물가게", "젓갈도매상", "멸치가게"],
    shape: "계단형", entrance: "df-front", hall: false, plainDoorways: true,
    rows: [["~", "df-cold"], ["df-front", "df-pack"]],
    open: [["df-front", "df-pack"]],
    rooms: [
      R("df-cold", 12, 8, F.conc, W.metal, {
        hang: ["m:wall-clock"],
        at: [
          ["m:freezer", 1, 2], ["m:freezer", 3, 2], ["m:rack", 6, 2], ["m:rack", 9, 2],
          ["m:pallet", 2, 5], ["m:pallet", 7, 5],
        ],
      }),
      R("df-front", 16, 10, F.conc, W.store, {
        hang: ["mart-sale-banner", "m:wall-clock"],
        at: [
          ["mart-gondola-cans", 1, 2], ["mart-gondola-cans", 4, 2], ["mart-cold-case", 11, 2],
          ["mart-rice-pallet", 2, 5], ["mart-rice-pallet", 11, 5],
          ["mart-scale-station", 1, 7], ["m:counter-register", 11, 7],
        ],
      }),
      R("df-pack", 10, 8, F.vinyl, W.store, {
        hang: ["m:notice-board"],
        at: [
          ["pub-mail-sort", 1, 2], ["m:rack", 7, 2],
          ["dept-gift-wrap", 2, 5], ["m:basket-stack", 7, 5],
        ],
      }),
    ],
  }),

  // 11. 오션뷰 로스터리 카페 — 에스프레소 바 + 통창 바다 전망석 + 로스팅 룸
  facility({
    cat: "음식점", p: "mc_kr_oceancafe", map: "kr-oceancafe", ko: "오션뷰 로스터리 카페",
    aliases: ["오션뷰카페", "바다카페", "항구카페", "로스터리카페"],
    shape: "L자형", entrance: "oc-bar", hall: false, plainDoorways: true,
    rows: [["oc-terrace", "~"], ["oc-bar", "oc-lounge"]],
    open: [["oc-terrace", "oc-bar"], ["oc-bar", "oc-lounge"]],
    rooms: [
      R("oc-terrace", 16, 8, F.dark, W.lobby, {
        hang: ["m:window-city", "m:window-city", "m:window-city", "m:window-city"],
        at: [
          ["home-monstera", 0, 2], ["home-monstera", 14, 2],
          ["lounge-sofa-cream", 2, 4], ["m:cafe-table", 7, 4], ["lounge-sofa-cream", 11, 4],
        ],
      }),
      R("oc-bar", 16, 11, F.oak, W.store, {
        hang: ["m:menu-board", "m:wall-clock", "m:art-frame"],
        at: [
          ["mart-cake-showcase", 8, 2], ["mart-bread-rack", 12, 2],
          ["mc-ogv2-cafe-espresso-bar", 2, 3],
          ["m:cafe-table", 2, 7], ["m:cafe-chair-e", 1, 7], ["m:cafe-chair-w", 3, 7],
          ["m:cafe-table", 12, 7], ["m:cafe-chair-e", 11, 7], ["m:cafe-chair-w", 13, 7],
        ],
      }),
      R("oc-lounge", 11, 9, F.stone, W.brick, {
        hang: ["m:art-frame", "m:window-city"],
        at: [
          ["jumbo-bakery-deck-oven", 1, 2], ["dept-glass-showcase", 7, 2],
          ["restaurant-booth-set", 6, 5],
        ],
      }),
    ],
  }),

  // 12. 연안 여객선 터미널 — 대합실 홀 + 매표 창구 + 승선 개찰·보안검색대 + 터미널 매점
  facility({
    cat: "교통시설", p: "mc_kr_ferryterm", map: "kr-ferryterm", ko: "연안 여객선 터미널",
    aliases: ["여객선터미널", "연안부두터미널", "국제여객터미널", "배터미널"],
    shape: "ㅗ자형", entrance: "ft-concourse", hall: false, plainDoorways: true,
    rows: [["~", "ft-gate", "~"], ["ft-ticket", "ft-concourse", "ft-shop"]],
    open: [["ft-gate", "ft-concourse"], ["ft-ticket", "ft-concourse"], ["ft-concourse", "ft-shop"]],
    rooms: [
      R("ft-gate", 20, 9, F.tile, W.metal, {
        hang: ["station-name-sign", "m:route-map", "m:wall-clock"],
        at: [
          ["mc-ogv2-subway-gates", 2, 4], ["tr-xray-lane", 8, 4], ["mc-ogv2-subway-gates", 14, 4],
        ],
      }),
      R("ft-ticket", 12, 9, F.stone, W.office, {
        hang: ["station-timetable", "m:wall-clock"],
        at: [
          ["jumbo-station-ticket-office", 1, 2], ["subway-ticket-machine", 8, 2], ["subway-ticket-machine", 9, 2],
          ["dept-directory-kiosk", 2, 6],
        ],
      }),
      R("ft-concourse", 20, 12, F.tile, W.lobby, {
        hang: ["tr-flight-board", "m:route-map", "m:wall-clock", "tr-flight-board"],
        at: [
          ["station-coin-lockers", 1, 2], ["station-coin-lockers", 3, 2], ["subway-vending-machine", 16, 2], ["subway-vending-machine", 18, 2],
          ["hosp-wait-row-s", 1, 5], ["hosp-wait-row-s", 15, 5],
          ["hosp-wait-row-s", 1, 8], ["hosp-wait-row-s", 15, 8],
        ],
      }),
      R("ft-shop", 11, 9, F.vinyl, W.store, {
        hang: ["m:menu-board"],
        at: [
          ["mc-ogv2-konbini-open-chill", 1, 2], ["mart-gondola-snack", 6, 2],
          ["konbini-counter", 1, 5], ["mart-gondola-water", 6, 5],
        ],
      }),
    ],
  }),

  // 13. 산복도로 다세대 주택 — 거실·주방·현관 + 안방 + 바다 전망 베란다·세탁실
  facility({
    cat: "주거시설", p: "mc_kr_hillhouse", map: "kr-hillhouse", ko: "산복도로 다세대 주택",
    aliases: ["산복도로주택", "언덕빌라", "옥탑주택"],
    shape: "계단형", entrance: "hl-living", hall: false, plainDoorways: true,
    rows: [["~", "hl-veranda"], ["hl-bed", "hl-living"]],
    open: [["hl-veranda", "hl-living"]],
    rooms: [
      R("hl-veranda", 12, 7, F.small, W.tile, {
        hang: ["m:window-day-park", "m:window-day-park", "m:window-day-park"],
        at: [
          ["home-washing-machine", 1, 2], ["home-monstera", 9, 2],
          ["home-drying-rack", 4, 4], ["m:planter", 10, 4],
        ],
      }),
      R("hl-bed", 11, 8, F.oak, W.home, {
        hang: ["m:window-curtain", "home-wall-ac"],
        at: [
          ["mc-ogv2-wardrobe-mirror", 5, 2], ["mc-ogv2-desk-home", 8, 2],
          ["mc-ogv2-bed-single", 1, 3], ["home-floor-lamp", 0, 6],
        ],
      }),
      R("hl-living", 14, 10, F.oak, W.home, {
        hang: ["m:wall-clock", "m:art-frame"],
        at: [
          ["mc-ogv2-kitchen-compact", 1, 2], ["mc-ogv2-fridge-home", 5, 2], ["mc-ogv2-tv-console", 8, 2], ["home-shoe-cabinet", 12, 2],
          ["home-dining-set", 1, 5], ["m:sofa", 9, 5],
          ["home-genkan-shoes", 1, 8],
        ],
      }),
    ],
  }),

  // 14. 자동차운전전문학원 — 수강접수·배차 로비 + 교통법규 학과강의실 + 실내 운전시뮬레이터 실습실
  facility({
    cat: "교육시설", p: "mc_kr_drivingschool", map: "kr-drivingschool", ko: "자동차운전전문학원",
    aliases: ["운전학원", "운전면허교습소", "운전면허학원", "자동차학원"],
    shape: "L자형", entrance: "ds-lobby", hall: false, plainDoorways: true,
    rows: [["ds-lecture", "~"], ["ds-lobby", "ds-sim"]],
    open: [["ds-lobby", "ds-sim"]],
    rooms: [
      R("ds-lecture", 16, 9, F.vinyl, W.office, {
        hang: ["projector-screen", "m:whiteboard", "m:wall-clock"],
        at: [
          ["m:filing", 1, 2], ["m:shelf-office", 13, 2],
          ["lecture-podium", 7, 3],
        ],
        grid: [["lecture-desk-row", 1, 5, 3, 2, 5, 2]],
      }),
      R("ds-lobby", 16, 11, F.stone, W.lobby, {
        hang: ["hosp-number-display", "m:route-map", "m:wall-clock"],
        at: [
          ["office-water-cooler", 0, 2], ["dept-directory-kiosk", 12, 2], ["subway-vending-machine", 14, 2],
          ["pub-service-window", 2, 3], ["pub-ticket-dispenser", 9, 4],
          ["hosp-wait-row-s", 1, 7], ["hosp-wait-row-s", 11, 7],
        ],
      }),
      R("ds-sim", 13, 9, F.pcbDark, W.office, {
        hang: ["m:notice-board", "m:wall-clock", "m:ac-wall"],
        at: [
          ["m:shelf-office", 1, 2], ["office-copier", 10, 2],
          ["pcb3-b2b-red-4", 2, 4],
        ],
      }),
    ],
  }),
];
