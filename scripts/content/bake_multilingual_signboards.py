#!/usr/bin/env python3
"""Authoritative 17-World, 4-Locale (`ko`, `en`, `ja`, `zh`) Signboard Slot & Catalog Baker.

1. Ensures commercial/institutional buildings in the 7 previously unslotted genre bundles
   (`cyberpunk_city`, `steampunk_city`, `wizarding_world`, `modern_campus`, `sf_station`,
   `desert_east`, `gothic_manor`) carry validated `parts: [{ id: "sign", kind: "sign", dx, dy, w, h }]`
   slots without altering existing tile IDs or non-sign `parts`.
2. Collects every `parts.sign` building across all 17 Genre Worlds (including Wave-3 `fm-f18-*`,
   `hg-f18-*`, `oz-f18-*` buildings) and writes `src/assets/multilingualSignboards.json` +
   `src/assets/multilingualSignboards.d.json.ts` with idiomatic 4-locale (`ko`, `en`, `ja`, `zh`)
   signboard text, genre-authentic pixel fascia style, pixel emblem icon, and `overlayKits` links.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src" / "assets"

TILESET_FILE_TO_ID: dict[str, str] = {
    "farmValleyTileset.json": "farm_valley",
    "hunterGateTileset.json": "hunter_gate",
    "occultZombieTileset.json": "occult_zombie",
    "murimWuxiaTileset.json": "murim_wuxia",
    "wastelandRuinsTileset.json": "wasteland_ruins",
    "skyIslandTileset.json": "sky_island",
    "prehistoricTileset.json": "prehistoric",
    "snowNorthTileset.json": "snow_north",
    "sengokuEdoTileset.json": "sengoku_edo",
    "pirateIslesTileset.json": "pirate_isles",
    "cyberpunkCityTileset.json": "cyberpunk_city",
    "steampunkCityTileset.json": "steampunk_city",
    "wizardingWorldTileset.json": "wizarding_world",
    "modernCampusTileset.json": "modern_campus",
    "sfStationTileset.json": "sf_station",
    "desertEastTileset.json": "desert_east",
    "gothicManorTileset.json": "gothic_manor",
}

TILESET_DEFAULT_STYLE: dict[str, str] = {
    "farm_valley": "farm_wood",
    "hunter_gate": "hunter_steel",
    "occult_zombie": "occult_grime",
    "murim_wuxia": "murim_lacquer",
    "wasteland_ruins": "wasteland_rust",
    "sky_island": "sky_aether",
    "prehistoric": "prehistoric_totem",
    "snow_north": "nordic_timber",
    "sengoku_edo": "sengoku_noren",
    "pirate_isles": "pirate_driftwood",
    "cyberpunk_city": "cyberpunk_neon",
    "steampunk_city": "steampunk_brass",
    "wizarding_world": "wizarding_gilt",
    "modern_campus": "campus_modern",
    "sf_station": "sf_holo",
    "desert_east": "desert_sandstone",
    "gothic_manor": "gothic_wrought",
}

# Slot coordinates (dx, dy, w, h) to ensure on the 7 previously unslotted genre bundles:
EXTRA_WORLD_SLOTS: dict[str, dict[str, tuple[int, int, int, int]]] = {
    "cyberpunkCityTileset.json": {
        "cp-v1-bld-subway-neon-entrance": (1, 1, 2, 1),
        "cp-v1-bld-01": (1, 4, 3, 1),
        "cp-v1-bld-02": (1, 4, 3, 1),
        "cp-v1-bld-03": (1, 4, 4, 1),
        "cp-v1-bld-04": (1, 4, 3, 1),
        "cp-v1-bld-05": (1, 4, 4, 1),
        "cp-v1-bld-06": (2, 4, 3, 1),
        "cp-v1-bld-07": (1, 4, 4, 1),
        "cp-v1-bld-08": (1, 5, 4, 1),
        "cp-v1-bld-09": (1, 4, 4, 1),
        "cp-v1-bld-10": (2, 4, 4, 1),
    },
    "steampunkCityTileset.json": {
        "sp-shop-gears": (1, 6, 2, 1),
        "sp-inn": (1, 7, 4, 1),
        "sp-tavern": (1, 5, 3, 1),
        "sp-station": (2, 5, 4, 1),
        "sp-guild-hall": (2, 7, 4, 1),
        "sp-workshop": (1, 4, 4, 1),
        "sp-lab": (1, 4, 4, 1),
        "sp-v2-house-02": (1, 4, 3, 1),
        "sp-v2-house-03": (1, 4, 3, 1),
        "sp-v2-house-04": (1, 4, 3, 1),
        "sp-v2-house-05": (1, 2, 3, 1),
        "sp-v2-house-07": (2, 4, 3, 1),
        "sp-v2-house-10": (2, 5, 3, 1),
        "sp-v4-viaduct-station": (3, 3, 4, 1),
    },
    "wizardingWorldTileset.json": {
        "wz-post-kit-office": (1, 4, 3, 1),
        "wz-ogv2-bld-wand-shop": (1, 4, 3, 1),
        "wz-ogv2-bld-apothecary-magic": (1, 4, 3, 1),
        "wz-ogv2-bld-owl-post-tower": (1, 5, 2, 1),
        "wz-v2-bld-great-hall": (2, 5, 4, 1),
        "wz-v2-bld-greenhouse": (1, 3, 4, 1),
        "wz-v2-bld-honeydukes": (1, 3, 4, 1),
        "wz-v2-bld-three-broomsticks": (2, 4, 3, 1),
        "wz-v2-bld-tome-scroll-shop": (1, 3, 3, 1),
        "wz-v2-bld-joke-shop": (1, 3, 3, 1),
    },
    "modernCampusTileset.json": {
        "mc-bld-school-8": (2, 8, 4, 1),
        "mc-bld-hall-9": (3, 6, 3, 1),
        "mc-bld-admin": (3, 6, 4, 1),
        "mc-bld-library": (3, 6, 4, 1),
        "mc-bld-union": (2, 6, 4, 1),
        "mc-bld-gym": (3, 4, 4, 1),
        "mc-bld-cafeteria": (2, 4, 4, 1),
        "mc-bld-lab": (1, 4, 4, 1),
    },
    "sfStationTileset.json": {
        "sf-lab-module": (1, 2, 3, 1),
        "sf-cargo-hangar": (2, 2, 3, 1),
        "sf-street-noodle-shop": (1, 1, 2, 1),
        "sf-street-arcade": (1, 1, 3, 1),
        "sf-street-club": (1, 1, 3, 1),
        "sf-street-clinic": (1, 1, 2, 1),
        "sf-street-capsule-hotel": (1, 3, 3, 1),
        "sf-street-data-center": (1, 2, 4, 1),
        "sf-street-drone-garage": (1, 1, 3, 1),
        "sf-street-transit-station": (1, 1, 4, 1),
    },
    "desertEastTileset.json": {
        "de-house-shop": (1, 2, 2, 1),
        "de-domed-hall": (1, 3, 4, 1),
        "de-palace": (3, 5, 4, 1),
        "de-wall-gate": (1, 1, 2, 1),
        "de-ziggurat": (2, 3, 3, 1),
        "de-caravanserai-gate": (1, 2, 4, 1),
    },
    "gothicManorTileset.json": {
        "gm-bld-gallery": (3, 7, 4, 1),
        "gm-bld-asylum": (3, 8, 4, 1),
        "gm-bld-orphanage": (2, 6, 4, 1),
        "gm-bld-chapel": (1, 6, 4, 1),
        "gm-bld-gatehouse": (2, 3, 3, 1),
        "gm-w12-manor-main-wing": (3, 5, 4, 1),
        "gm-w12-crimson-chapel": (2, 6, 4, 1),
        "gm-w12-conservatory-glass": (2, 3, 3, 1),
    },
}

# Master 4-Locale Catalog: kitId -> (emblem, ko, en, ja, zh, optional_overlay_kits)
CATALOG: dict[str, tuple[str, str, str, str, str, dict[str, str]]] = {
    # ── 1. farm_valley (existing + Wave-3) ──
    "fm-bld-farmers-market-hall": ("wheat", "별빛직판장", "FARM MARKET", "星光直売所", "星光农贸", {"ko": "fm-sign-ko-farmers-market"}),
    "fm-f18-bld-seed-general-store": ("herb", "푸른종자상회", "SEED & FEED", "青葉種苗店", "青叶种苗店", {}),
    "fm-f18-bld-dairy-creamery": ("mug", "목장치즈공방", "CREAMERY", "牧場チーズ工房", "牧场奶酪坊", {}),
    "fm-f18-bld-village-bakery": ("wheat", "밀밭화덕빵집", "MILL BAKERY", "麦畑ベーカリー", "麦田烘焙坊", {}),
    "fm-f18-bld-cider-tavern-inn": ("mug", "황금사과여관", "CIDER INN", "林檎亭宿屋", "金苹果旅馆", {}),
    "fm-f18-bld-country-smithy": ("anvil", "무쇠농기구방", "FARM SMITHY", "野鍛冶工房", "乡村铁匠铺", {}),
    "fm-f18-bld-animal-vet-clinic": ("emerald_cross", "초원동물병원", "VET CLINIC", "草原動物病院", "草原兽医站", {}),
    "fm-f18-bld-town-grange-hall": ("bell", "풍년마을회관", "GRANGE HALL", "豊年村役場", "丰年村公所", {}),
    "fm-f18-bld-horse-riding-stable": ("shield", "바람갈기마구간", "HORSE STABLE", "風鬣厩舎", "疾风马厩", {}),
    "fm-f18-bld-riverside-millhouse": ("gear", "물레방앗간", "WATER MILL", "水車製粉所", "水车磨坊", {}),
    "fm-f18-bld-honey-apiary-shed": ("potion", "햇살양봉원", "HONEY APIARY", "陽だまり養蜂", "暖阳蜂房", {}),
    "fm-f18-bld-flower-conservatory": ("herb", "유리꽃온실", "FLORA HOUSE", "硝子花温室", "琉璃花房", {}),

    # ── 2. hunter_gate (existing + Wave-3) ──
    "hg-bld-hunter-assoc-hq": ("shield", "대한헌터협회", "HUNTER HQ", "ハンター協会", "猎人协会", {"ko": "hg-sign-ko-assoc-hq"}),
    "hg-bld-top-guild-tower": ("sword", "아크길드타워", "S-GUILD HQ", "アークギルド", "方舟公会塔", {"ko": "hg-sign-ko-guild-tower"}),
    "hg-bld-mana-crystal-exchange": ("crystal", "마정석거래소", "MANA EXCH", "魔晶石取引所", "魔晶交易所", {"ko": "hg-sign-ko-mana-exchange"}),
    "hg-bld-artifact-armory-shop": ("sword", "성유물무구점", "RELIC ARMS", "聖遺物武具店", "圣遗武装店", {"ko": "hg-sign-ko-artifact-shop"}),
    "hg-bld-awakening-clinic": ("emerald_cross", "마력회복센터", "MANA CLINIC", "魔力回復院", "魔力康复院", {"ko": "hg-sign-ko-awakening-clinic"}),
    "hg-bld-raid-outpost-bunker": ("shield", "게이트통제소", "RAID BUNKER", "ゲート指令所", "裂隙指挥所", {"ko": "hg-sign-ko-raid-outpost"}),
    "hg-f18-bld-hunter-academy": ("star", "헌터아카데미", "ACADEMY", "ハンター学園", "猎人学院", {}),
    "hg-f18-bld-relic-auction-house": ("coin", "유물경매장", "AUCTION HALL", "遺物競売場", "遗物拍卖行", {}),
    "hg-f18-bld-rune-forge-workshop": ("anvil", "룬단조공방", "RUNE FORGE", "ルーン鍛冶場", "符文锻造坊", {}),
    "hg-f18-bld-elixir-alchemy-lab": ("potion", "엘릭서연구소", "ELIXIR LAB", "霊薬研究所", "灵药研究所", {}),
    "hg-f18-bld-black-market-den": ("key", "그림자거래소", "BLACK MARKET", "闇ブローカー", "暗影黑市", {}),
    "hg-f18-bld-gate-monitoring-center": ("crystal", "차원관측국", "GATE RADAR", "次元観測局", "次元监测局", {}),
    "hg-f18-bld-hunter-med-center": ("emerald_cross", "이능응급의료원", "HUNTER MED", "異能救急院", "异能急救院", {}),
    "hg-f18-bld-mercenary-pub-lounge": ("mug", "뱅가드펍", "HUNTER PUB", "傭兵酒場", "先锋猎人吧", {}),
    "hg-f18-str-gate-containment-arch": ("shield", "위험통제구역", "GATE ZONE", "封鎖ゲート", "裂隙封锁区", {}),
    "hg-f18-str-raid-command-tent": ("star", "레이드지휘소", "RAID HQ", "討伐本部幕舎", "讨伐指挥帐", {}),

    # ── 3. occult_zombie (existing + Wave-3) ──
    "oz-bld-abandoned-hospital": ("emerald_cross", "세광종합병원", "SEGWANG MED", "世光総合病院", "世光综合医院", {"ko": "oz-sign-ko-hospital"}),
    "oz-bld-shaman-shrine": ("ward", "천지신당", "SPIRIT SHRINE", "天地神堂", "天地神堂", {"ko": "oz-sign-ko-shaman-shrine"}),
    "oz-bld-looted-mart": ("coin", "우리할인마트", "WOORI MART", "ウリマート", "友利超市", {"ko": "oz-sign-ko-looted-mart"}),
    "oz-bld-military-checkpoint": ("shield", "방역통제초소", "QUARANTINE", "防疫検問所", "防疫检问所", {"ko": "oz-sign-ko-checkpoint"}),
    "oz-bld-subway-shelter-entrance": ("lantern", "지하대피소", "SHELTER", "地下避難所", "地铁避难所", {"ko": "oz-sign-ko-subway-shelter"}),
    "oz-f18-bld-quarantined-highschool": ("book", "세광고교", "HIGH SCHOOL", "世光高校", "世光高中", {}),
    "oz-f18-bld-barricaded-police-box": ("shield", "중앙파출소", "POLICE BOX", "中央交番", "中央派出所", {}),
    "oz-f18-bld-sealed-pharmacy": ("emerald_cross", "푸른십자약국", "PHARMACY", "緑十字薬局", "绿十字药房", {}),
    "oz-f18-bld-shuttered-convenience": ("mug", "별빛편의점", "24H MART", "24Hコンビニ", "星光便利店", {}),
    "oz-f18-bld-mountain-bell-pavilion": ("bell", "봉인범종각", "BELL SHRINE", "封印鐘楼閣", "封印钟楼阁", {}),
    "oz-f18-bld-occult-bookshop": ("book", "기담고서점", "OCCULT BOOKS", "怪談古書店", "怪谈古书店", {}),
    "oz-f18-bld-funeral-memorial-hall": ("lantern", "평안장례식장", "MEMORIAL", "平安斎場", "平安殡仪馆", {}),
    "oz-f18-bld-fire-rescue-station": ("shield", "119안전센터", "FIRE RESCUE", "消防救助署", "消防救援站", {}),
    "oz-f18-bld-rooftop-survivor-shack": ("star", "옥상구조캠프", "SOS CAMP", "屋上救難所", "天台求救营", {}),
    "oz-f18-bld-bamboo-hermit-hut": ("ward", "산신부적암", "TALISMAN HUT", "護符山庵", "护符山庵", {}),

    # ── 4. murim_wuxia ──
    "mu-w12-escort-bureau": ("shield", "용문표국", "ESCORT HQ", "龍門鏢局", "龙门镖局", {"ko": "mu-sign-ko-escort-hq"}),
    "mu-w12-grand-inn-2f": ("mug", "태화객잔", "TAIHUA INN", "太和客棧", "太和客栈", {"ko": "mu-sign-ko-grand-inn"}),
    "mu-w12-courtesan-pavilion": ("lantern", "취홍루", "PEONY HALL", "酔紅楼", "醉红楼", {"ko": "mu-sign-ko-courtesan-pavilion"}),
    "mu-w12-black-market-den": ("coin", "귀시전당포", "GHOST PAWN", "鬼市質屋", "鬼市当铺", {"ko": "mu-sign-ko-black-market"}),
    "mu-w12-herb-drying-pavilion": ("herb", "약왕의관", "HERB HALL", "薬王医館", "药王医馆", {"ko": "mu-sign-ko-herb-pavilion"}),
    "mu-w12-sutra-pagoda": ("scroll", "장경각", "SUTRA TOWER", "蔵経閣", "藏经阁", {"ko": "mu-sign-ko-sutra-pagoda"}),
    "mu-f18-bld-orthodox-master-hall": ("sword", "정무대전", "SECT HALL", "正武大殿", "正武大殿", {}),
    "mu-f18-bld-divine-sword-forge": ("anvil", "신병주검각", "SWORD FORGE", "神兵鋳剣閣", "神兵铸剑阁", {}),
    "mu-f18-bld-jianghu-money-house": ("coin", "사해전장", "SILVER BANK", "四海銭荘", "四海钱庄", {}),
    "mu-f18-bld-unorthodox-venom-hall": ("potion", "만독기관각", "VENOM HALL", "万毒機関閣", "万毒机关阁", {}),
    "mu-f18-bld-silk-brocade-atelier": ("scroll", "운금비단방", "SILK HOUSE", "雲錦綢緞坊", "云锦绸缎坊", {}),
    "mu-f18-bld-escort-horse-stables": ("shield", "천리마구간", "WAR STABLE", "千里馬廐", "千里马厩", {}),
    "mu-f18-bld-martial-duel-pavilion": ("sword", "천하비무대", "DUEL STAGE", "天下比武台", "天下比武台", {}),
    "mu-f18-bld-mechanism-trap-tower": ("gear", "기관감시루", "TRAP TOWER", "機関望楼", "机关望楼", {}),
    "mu-f18-bld-shadow-assassin-pavilion": ("key", "영자암살루", "SHADOW DEN", "影字暗殺楼", "影字暗杀楼", {}),

    # ── 5. pirate_isles ──
    "pi-f18-bld-shipwreck-rum-tavern": ("mug", "검은닻주점", "BLACK ANCHOR", "黒錨酒場", "黑锚朗姆酒馆", {}),
    "pi-f18-bld-governor-bastion-fort": ("shield", "총독부요새", "FORT BASTION", "総督府砦", "总督府堡垒", {}),
    "pi-f18-bld-smuggler-cove-warehouse": ("anchor", "암초밀수창고", "COVE DEPOT", "暗礁密輸庫", "暗礁走私仓", {}),
    "pi-f18-bld-cartographer-compass-shop": ("anchor", "해도나침반점", "SEA CHARTS", "海図羅針盤店", "海图罗盘店", {}),

    # ── 6. prehistoric ──
    "pr-f18-bld-mammoth-chieftain-hall": ("star", "엄니족장회관", "CHIEF HALL", "巨牙族長館", "巨牙酋长厅", {}),
    "pr-f18-bld-obsidian-flint-smithy": ("anvil", "흑요석공방", "FLINT FORGE", "黒曜石工房", "黑曜石工坊", {}),
    "pr-f18-bld-shaman-spirit-cave": ("ward", "정령주술동굴", "SPIRIT CAVE", "精霊呪術窟", "精灵巫术洞", {}),
    "pr-f18-bld-hunter-longhouse": ("sword", "사냥꾼장옥", "HUNTER LODGE", "狩人の長屋", "猎人长屋", {}),
    "pr-f18-bld-dino-tamer-corral-lodge": ("shield", "공룡조련산장", "DINO CORRAL", "恐竜調教小屋", "恐龙驯养屋", {}),
    "pr-f18-bld-amber-shell-trader": ("coin", "호박교역소", "AMBER TRADE", "琥珀交易処", "琥珀交易站", {}),
    "pr-f18-bld-herbalist-medicine-hut": ("herb", "원시약초막", "HERB HUT", "薬草師の小屋", "草药师木屋", {}),
    "pr-f18-bld-meat-smokehouse": ("bowl", "훈제건조장", "SMOKEHOUSE", "燻製乾燥小屋", "熏肉干燥屋", {}),
    "pr-f18-bld-clay-pottery-kiln-hut": ("potion", "적토토기가마", "CLAY KILN", "赤土土器窯", "红土陶器窑", {}),

    # ── 7. sengoku_edo ──
    "se-f18-bld-tenshu-castle-keep": ("shield", "백로천수각", "CASTLE KEEP", "白鷺天守閣", "白鹭天守阁", {}),
    "se-f18-bld-samurai-bukeyashiki-gate": ("sword", "무가저택문", "SAMURAI GATE", "武家屋敷門", "武家宅邸门", {}),
    "se-f18-bld-katana-swordsmith-kajiya": ("anvil", "명검카지야", "BLADE SMITH", "名刀鍛冶屋", "名刀锻冶屋", {}),
    "se-f18-bld-sake-brewery-sakagura": ("mug", "청주양조장", "SAKE BREWERY", "銘酒酒蔵", "清酒酿造藏", {}),
    "se-f18-bld-kabuki-shibai-theater": ("lantern", "에도가부키좌", "KABUKI STAGE", "江戸歌舞伎座", "江户歌舞伎座", {}),
    "se-f18-bld-tanegashima-gun-arsenal": ("gear", "화약철포고", "GUN ARSENAL", "鉄砲火薬庫", "铁炮火药库", {}),
    "se-f18-bld-shinobi-karakuri-yashiki": ("key", "인법비밀저택", "SHINOBI DEN", "忍法絡繰屋敷", "忍法机关屋", {}),

    # ── 8. sky_island ──
    "si-f18-bld-aether-sanctum": ("crystal", "에테르성소", "SKY SANCTUM", "蒼穹聖堂", "苍穹以太圣所", {}),
    "si-f18-bld-airship-guild-hall": ("anchor", "비공정길드", "SKY GUILD", "飛空艇ギルド", "飞空艇公会", {}),
    "si-f18-bld-cloud-inn-tavern": ("mug", "구름항구여관", "CLOUD INN", "雲港の宿屋", "云港旅馆", {}),
    "si-f18-bld-wind-smithy-forge": ("anvil", "바람대장간", "WIND FORGE", "風車鍛冶工房", "风车铁匠铺", {}),
    "si-f18-bld-star-observatory": ("star", "별자리천문대", "OBSERVATORY", "星見天文台", "观星天文台", {}),
    "si-f18-bld-crystal-apothecary": ("potion", "수정연금약방", "CRYSTAL LAB", "結晶錬金薬房", "水晶炼金药房", {}),
    "si-f18-bld-sky-merchant-bazaar": ("coin", "천공교역상회", "SKY BAZAAR", "天空交易商会", "天空贸易商会", {}),
    "si-f18-bld-airship-hangar-bay": ("gear", "비공정격납고", "SKY HANGAR", "飛空艇格納庫", "飞空艇机库", {}),
    "si-f18-bld-cartographer-hall": ("scroll", "천공해도관", "CHART HALL", "天空海図館", "天空星图馆", {}),

    # ── 9. snow_north ──
    "sn-f18-bld-jarl-mead-great-hall": ("mug", "서리늑대회당", "MEAD HALL", "霜狼の大広間", "霜狼蜜酒大厅", {}),
    "sn-f18-bld-frost-rune-cathedral": ("star", "빙하룬성당", "FROST ABBEY", "氷河ルーン聖堂", "冰川符文圣堂", {}),
    "sn-f18-bld-dwarven-snow-forge": ("anvil", "서리강철공방", "FROST FORGE", "氷鉄ドワーフ炉", "霜铁矮人锻坊", {}),
    "sn-f18-bld-arctic-hunter-guild": ("sword", "설원사냥길드", "HUNTER LODGE", "雪原狩猟ギルド", "雪原狩猎公会", {}),
    "sn-f18-bld-icebreaker-wharf-house": ("anchor", "피오르부두창고", "FJORD WHARF", "氷海埠頭倉庫", "峡湾破冰船坞", {}),
    "sn-f18-bld-snow-onsen-bathhouse": ("potion", "설산노천온천", "HOT SPRINGS", "雪見露天温泉", "雪山露天温泉", {}),
    "sn-f18-bld-fur-apothecary-shop": ("herb", "북방모피약방", "FUR & HERBS", "北方毛皮薬房", "北方毛皮药房", {}),
    "sn-f18-bld-husky-sled-kennel": ("shield", "개썰매역참", "SLED STATION", "犬橇宿場", "雪橇犬驿站", {}),

    # ── 10. wasteland_ruins ──
    "wl-w12-scrap-saloon-bar": ("mug", "녹슨고철주점", "RUST SALOON", "錆鉄サルーン", "锈铁废土酒馆", {"ko": "wl-sign-ko-saloon"}),
    "wl-f18-bld-thunderdome-arena-gate": ("sword", "썬더돔투기장", "THUNDERDOME", "サンダードーム", "雷霆角斗场", {}),
    "wl-f18-bld-railcar-diner-shack": ("bowl", "폐객차식당", "RAIL DINER", "廃車両ダイナー", "废车厢餐吧", {}),
    "wl-f18-bld-rad-medbay-clinic": ("emerald_cross", "방사능의무동", "RAD MEDBAY", "除染救護所", "辐射急救站", {}),
    "wl-f18-bld-hydro-greenhouse-dome": ("herb", "수경재배온실", "HYDRO DOME", "水耕栽培ドーム", "水培生态穹顶", {}),
    "wl-f18-bld-rig-garage-workshop": ("gear", "고철차량정비고", "RIG GARAGE", "改造車整備庫", "战车改装厂", {}),
    "wl-f18-bld-gun-ammo-armory": ("shield", "탄약무기고", "AMMO DEPOT", "弾薬武器庫", "弹药军火库", {}),
    "wl-f18-bld-mutant-bio-research-pod": ("potion", "변이격리연구돔", "BIO LAB POD", "変異隔離ラボ", "变异研究舱", {}),
    "wl-f18-bld-water-purifier-pump-house": ("crystal", "정수펌프실", "CLEAN WATER", "浄水ポンプ所", "净水泵站", {}),

    # ── 11. cyberpunk_city ──
    "cp-v1-bld-subway-neon-entrance": ("star", "네온메트로", "METRO LINE", "ネオン地下鉄", "霓虹地铁站", {}),
    "cp-v1-bld-01": ("bowl", "전뇌심야라멘", "CYBER RAMEN", "電脳深夜拉麺", "赛博深夜拉面", {}),
    "cp-v1-bld-02": ("emerald_cross", "크롬리퍼닥", "RIPPERDOC", "クロム義体医", "义体诊所", {}),
    "cp-v1-bld-03": ("mug", "네온24편의점", "NEON MART 24", "ネオン24売店", "霓虹24便利店", {}),
    "cp-v1-bld-04": ("coin", "구룡전당포", "CYBER PAWN", "九龍電脳質屋", "九龙电子当铺", {}),
    "cp-v1-bld-05": ("crystal", "넷러너카페", "NET CAFE", "ネット潜入喫茶", "黑客潜行咖啡", {}),
    "cp-v1-bld-06": ("gear", "드론임플란트", "DRONE TECH", "ドローン義肢", "无人机义肢坊", {}),
    "cp-v1-bld-07": ("coin", "크라운상회", "CROWN TRADE", "クラウン商会", "皇冠黑市商行", {}),
    "cp-v1-bld-08": ("lantern", "구룡캡슐하숙", "CAPSULE HAB", "九龍カプセル宿", "九龙胶囊公寓", {}),
    "cp-v1-bld-09": ("mug", "신스웨이브바", "SYNTH CLUB", "シンス夜想曲", "合成波夜店", {}),
    "cp-v1-bld-10": ("emerald_cross", "메가메디마트", "MEDIMART", "メガ医薬マート", "巨企医药超市", {}),

    # ── 12. steampunk_city ──
    "sp-shop-gears": ("gear", "황동태엽상점", "GEARWORKS", "真鍮歯車商会", "黄铜齿轮店", {}),
    "sp-inn": ("key", "증기역참여관", "GRAND INN", "蒸気宿場ホテル", "蒸汽驿站旅馆", {}),
    "sp-tavern": ("mug", "코그앤피스톤", "PISTON PUB", "歯車と蒸気亭", "齿轮活塞酒馆", {}),
    "sp-station": ("bell", "중앙증기역", "STEAM STN", "中央蒸気駅", "中央蒸汽火车站", {}),
    "sp-guild-hall": ("shield", "발명가조합관", "GUILD HALL", "発明家組合館", "发明家公会厅", {}),
    "sp-workshop": ("anvil", "보일러기공소", "IRON WORKS", "蒸気機工工房", "蒸汽机工坊", {}),
    "sp-lab": ("potion", "전류연금원", "TESLA LAB", "電弧錬金研", "电弧炼金院", {}),
    "sp-v2-house-02": ("gear", "왕립시계공방", "CLOCKMAKER", "王立時計工房", "皇家钟表坊", {}),
    "sp-v2-house-03": ("gear", "오토마톤공방", "AUTOMATA", "自動人形工房", "自动人偶工坊", {}),
    "sp-v2-house-04": ("emerald_cross", "테슬라약방", "ETHER APOTH", "エーテル薬局", "以太炼金药房", {}),
    "sp-v2-house-05": ("wheat", "스팀베이커리", "STEAM CAFE", "蒸気珈琲パン", "蒸汽咖啡烘焙", {}),
    "sp-v2-house-07": ("mug", "브래스그리핀", "GRIFFIN PUB", "真鍮グリフィン亭", "黄铜狮鹫酒馆", {}),
    "sp-v2-house-10": ("scroll", "왕립양장백화", "ROYAL EMPOR", "王立百貨商会", "皇家百货商行", {}),
    "sp-v4-viaduct-station": ("bell", "고가철도역", "VIADUCT STN", "高架鉄道駅", "高架铁路车站", {}),

    # ── 13. wizarding_world ──
    "wz-post-kit-office": ("scroll", "부엉이우체국", "OWL POST", "梟郵便局", "猫头鹰邮局", {}),
    "wz-ogv2-bld-wand-shop": ("star", "지팡이장인점", "WANDMAKER", "魔法杖工房", "魔杖匠人店", {}),
    "wz-ogv2-bld-apothecary-magic": ("potion", "마법약재상", "APOTHECARY", "魔法薬材店", "魔药材料行", {}),
    "wz-ogv2-bld-owl-post-tower": ("bell", "부엉이우편탑", "OWL TOWER", "梟郵便塔", "猫头鹰邮政塔", {}),
    "wz-v2-bld-great-hall": ("star", "마법대연회장", "GREAT HALL", "魔法大広間", "魔法大礼堂", {}),
    "wz-v2-bld-greenhouse": ("herb", "약초학온실동", "HERBOLOGY", "薬草学温室", "草药学温室", {}),
    "wz-v2-bld-honeydukes": ("mug", "허니듀크과자", "HONEYDUKES", "魔法菓子店", "蜂蜜公爵糖果", {}),
    "wz-v2-bld-three-broomsticks": ("mug", "스리브룸주점", "3 BROOMS", "三本の箒酒場", "三把扫帚酒吧", {}),
    "wz-v2-bld-tome-scroll-shop": ("book", "마도서고서점", "TOME SHOP", "魔導書古書店", "魔导书古书店", {}),
    "wz-v2-bld-joke-shop": ("star", "마법장난감점", "JOKE SHOP", "魔法悪戯玩具", "魔法笑话玩具店", {}),

    # ── 14. modern_campus ──
    "mc-bld-school-8": ("book", "청운고교본관", "MAIN SCHOOL", "青雲高校本館", "青云高中主楼", {}),
    "mc-bld-hall-9": ("book", "인문대강의동", "LECTURE HALL", "人文学講義棟", "人文教学楼", {}),
    "mc-bld-admin": ("shield", "대학본부청사", "ADMIN HALL", "大学本部棟", "大学行政主楼", {}),
    "mc-bld-library": ("book", "중앙학술도서관", "LIBRARY", "中央図書館", "中央学术图书馆", {}),
    "mc-bld-union": ("mug", "학생복지회관", "STUDENT HUB", "学生会館", "学生中心", {}),
    "mc-bld-gym": ("star", "실내체육관", "GYMNASIUM", "総合体育館", "综合体育馆", {}),
    "mc-bld-cafeteria": ("bowl", "학생식당동", "CAFETERIA", "学生食堂", "学生餐厅", {}),
    "mc-bld-lab": ("potion", "이공학연구동", "SCIENCE LAB", "理工学研究棟", "理工实验楼", {}),

    # ── 15. sf_station ──
    "sf-lab-module": ("crystal", "궤도바이오랩", "ORBITAL LAB", "軌道研究棟", "轨道研究舱", {}),
    "sf-cargo-hangar": ("gear", "셔틀화물격납", "CARGO BAY", "貨物格納庫", "穿梭机货舱", {}),
    "sf-street-noodle-shop": ("bowl", "성간우주국수", "ASTRO NOODLE", "星間ラーメン", "星际拉面馆", {}),
    "sf-street-arcade": ("star", "홀로아케이드", "HOLO ARCADE", "ホロゲーム館", "全息电玩城", {}),
    "sf-street-club": ("mug", "제로지클럽", "ZERO-G CLUB", "無重力クラブ", "零重力夜店", {}),
    "sf-street-clinic": ("emerald_cross", "메디베이의원", "MEDBAY", "軌道診療所", "医疗舱诊所", {}),
    "sf-street-capsule-hotel": ("key", "궤도캡슐호텔", "POD HOTEL", "軌道カプセル", "轨道太空舱旅馆", {}),
    "sf-street-data-center": ("crystal", "양자데이터국", "QUANTUM CORE", "量子データ局", "量子数据中心", {}),
    "sf-street-drone-garage": ("gear", "로버정비독", "DROID DOCK", "ドロイド整備", "无人机维修坞", {}),
    "sf-street-transit-station": ("anchor", "궤도환승역", "TRANSIT HUB", "軌道乗換駅", "轨道换乘总站", {}),

    # ── 16. desert_east ──
    "de-house-shop": ("coin", "오아시스상점", "BAZAAR SHOP", "砂漠の雑貨商", "绿洲杂货铺", {}),
    "de-domed-hall": ("lantern", "황금돔다관", "DOMED HALL", "黄金ドーム館", "黄金穹顶茶馆", {}),
    "de-palace": ("star", "술탄대궁전", "SULTAN PALACE", "スルタン宮殿", "苏丹大王宫", {}),
    "de-wall-gate": ("shield", "사막성문루", "OASIS GATE", "砂城の大門", "绿洲城门楼", {}),
    "de-ziggurat": ("ward", "태양지구라트", "SUN ZIGGURAT", "太陽の聖塔", "太阳阶梯神庙", {}),
    "de-caravanserai-gate": ("key", "대상숙소역참", "CARAVAN INN", "隊商宿キャラバン", "商队驿站旅馆", {}),

    # ── 17. gothic_manor ──
    "gm-bld-gallery": ("scroll", "고딕미술관", "ART GALLERY", "ゴシック美術館", "哥特美术馆", {}),
    "gm-bld-asylum": ("emerald_cross", "안개요양원", "SANITARIUM", "霧の療養院", "迷雾疗养院", {}),
    "gm-bld-orphanage": ("bell", "성수도고아원", "ORPHANAGE", "聖修道孤児院", "圣修道孤儿院", {}),
    "gm-bld-chapel": ("star", "장미창예배당", "ROSE CHAPEL", "薔薇窓礼拝堂", "玫瑰窗礼拜堂", {}),
    "gm-bld-gatehouse": ("shield", "저택정문루", "MANOR GATE", "館の正門楼", "庄园正门楼", {}),
    "gm-w12-manor-main-wing": ("key", "블랙우드저택", "MANOR HALL", "黒森の大邸宅", "黑森大庄园", {}),
    "gm-w12-crimson-chapel": ("star", "진홍예배당", "CRIMSON ABBEY", "深紅の礼拝堂", "绯红礼拜堂", {}),
    "gm-w12-conservatory-glass": ("herb", "야간유리온실", "CONSERVATORY", "月影の硝子温室", "月影玻璃温室", {}),
}

# Fallback slot positions for Wave-3 buildings before Wave-3 bake runs, so the catalog is 100% populated immediately:
WAVE3_PENDING_SLOTS: dict[str, tuple[str, int, int, int, int]] = {
    "fm-f18-bld-seed-general-store": ("farm_valley", 2, 3, 3, 1),
    "fm-f18-bld-dairy-creamery": ("farm_valley", 2, 3, 3, 1),
    "fm-f18-bld-village-bakery": ("farm_valley", 1, 3, 4, 1),
    "fm-f18-bld-cider-tavern-inn": ("farm_valley", 2, 4, 4, 1),
    "fm-f18-bld-country-smithy": ("farm_valley", 2, 3, 3, 1),
    "fm-f18-bld-animal-vet-clinic": ("farm_valley", 1, 3, 4, 1),
    "fm-f18-bld-town-grange-hall": ("farm_valley", 2, 4, 4, 1),
    "fm-f18-bld-horse-riding-stable": ("farm_valley", 2, 3, 4, 1),
    "fm-f18-bld-riverside-millhouse": ("farm_valley", 2, 3, 3, 1),
    "fm-f18-bld-honey-apiary-shed": ("farm_valley", 1, 2, 3, 1),
    "fm-f18-bld-flower-conservatory": ("farm_valley", 1, 3, 4, 1),

    "hg-f18-bld-hunter-academy": ("hunter_gate", 2, 4, 4, 1),
    "hg-f18-bld-relic-auction-house": ("hunter_gate", 2, 4, 4, 1),
    "hg-f18-bld-rune-forge-workshop": ("hunter_gate", 2, 3, 3, 1),
    "hg-f18-bld-elixir-alchemy-lab": ("hunter_gate", 2, 3, 3, 1),
    "hg-f18-bld-black-market-den": ("hunter_gate", 1, 3, 4, 1),
    "hg-f18-bld-gate-monitoring-center": ("hunter_gate", 2, 4, 4, 1),
    "hg-f18-bld-hunter-med-center": ("hunter_gate", 2, 4, 3, 1),
    "hg-f18-bld-mercenary-pub-lounge": ("hunter_gate", 2, 3, 3, 1),
    "hg-f18-str-gate-containment-arch": ("hunter_gate", 2, 1, 3, 1),
    "hg-f18-str-raid-command-tent": ("hunter_gate", 1, 2, 4, 1),

    "oz-f18-bld-quarantined-highschool": ("occult_zombie", 3, 4, 3, 1),
    "oz-f18-bld-barricaded-police-box": ("occult_zombie", 1, 3, 4, 1),
    "oz-f18-bld-sealed-pharmacy": ("occult_zombie", 1, 3, 4, 1),
    "oz-f18-bld-shuttered-convenience": ("occult_zombie", 1, 3, 4, 1),
    "oz-f18-bld-mountain-bell-pavilion": ("occult_zombie", 1, 2, 4, 1),
    "oz-f18-bld-occult-bookshop": ("occult_zombie", 1, 3, 4, 1),
    "oz-f18-bld-funeral-memorial-hall": ("occult_zombie", 2, 4, 4, 1),
    "oz-f18-bld-fire-rescue-station": ("occult_zombie", 2, 4, 4, 1),
    "oz-f18-bld-rooftop-survivor-shack": ("occult_zombie", 1, 2, 4, 1),
    "oz-f18-bld-bamboo-hermit-hut": ("occult_zombie", 2, 3, 2, 1),
}


def main() -> None:
    # 1. Inject validated parts.sign into the 7 previously unslotted Tileset JSONs
    updated_files = 0
    for fn_name, slot_map in EXTRA_WORLD_SLOTS.items():
        p = ASSETS / fn_name
        doc = json.loads(p.read_text(encoding="utf-8"))
        changed = False
        for kit in doc.get("structureKits", []):
            kid = kit["id"]
            if kid not in slot_map:
                continue
            dx, dy, w, h = slot_map[kid]
            kw, kh = int(kit["width"]), int(kit["height"])
            assert 0 <= dx and dx + w <= kw and 0 <= dy and dy + h <= kh, (
                f"Invalid slot {kid}: ({dx},{dy} {w}x{h}) outside {kw}x{kh}"
            )
            parts = list(kit.get("parts") or [])
            sign_part = {
                "id": "sign",
                "kind": "sign",
                "dx": dx,
                "dy": dy,
                "w": w,
                "h": h,
                "note": "다국어 간판 오버레이 슬롯",
            }
            idx = next((i for i, pt in enumerate(parts) if pt.get("kind") == "sign"), -1)
            if idx >= 0:
                if parts[idx] != sign_part:
                    parts[idx] = sign_part
                    changed = True
            else:
                parts.append(sign_part)
                changed = True
            kit["parts"] = parts
        if changed:
            p.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            updated_files += 1

    # 2. Collect all actual slots from all 17 Genre Tileset JSONs
    entries: list[dict] = []
    seen_kits: set[str] = set()
    for fn_name, tid in TILESET_FILE_TO_ID.items():
        p = ASSETS / fn_name
        doc = json.loads(p.read_text(encoding="utf-8"))
        for kit in doc.get("structureKits", []):
            kid = kit["id"]
            sign_pts = [pt for pt in (kit.get("parts") or []) if pt.get("kind") == "sign"]
            if not sign_pts:
                continue
            pt = sign_pts[0]
            assert kid in CATALOG, f"Missing 4-locale catalog entry for slotted building {tid}/{kid}"
            emblem, ko, en, ja, zh, ov = CATALOG[kid]
            entry: dict = {
                "kitId": kid,
                "tilesetId": tid,
                "partId": pt.get("id", "sign"),
                "dx": int(pt["dx"]),
                "dy": int(pt["dy"]),
                "w": int(pt["w"]),
                "h": int(pt["h"]),
                "style": TILESET_DEFAULT_STYLE[tid],
                "emblem": emblem,
                "labels": {"ko": ko, "en": en, "ja": ja, "zh": zh},
            }
            if ov:
                entry["overlayKits"] = ov
            entries.append(entry)
            seen_kits.add(kid)

    # 3. Also include Wave-3 pending buildings so the catalog already knows them before/after bake
    for kid, (tid, dx, dy, w, h) in WAVE3_PENDING_SLOTS.items():
        if kid in seen_kits:
            continue
        emblem, ko, en, ja, zh, ov = CATALOG[kid]
        entry = {
            "kitId": kid,
            "tilesetId": tid,
            "partId": "sign",
            "dx": dx,
            "dy": dy,
            "w": w,
            "h": h,
            "style": TILESET_DEFAULT_STYLE[tid],
            "emblem": emblem,
            "labels": {"ko": ko, "en": en, "ja": ja, "zh": zh},
        }
        if ov:
            entry["overlayKits"] = ov
        entries.append(entry)
        seen_kits.add(kid)

    out_doc = {
        "version": 1,
        "locales": ["ko", "en", "ja", "zh"],
        "entries": entries,
    }
    out_json = ASSETS / "multilingualSignboards.json"
    out_json.write_text(json.dumps(out_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    out_dts = ASSETS / "multilingualSignboards.d.json.ts"
    out_dts.write_text(
        "declare const data: {\n"
        "  readonly version: number;\n"
        "  readonly locales: readonly string[];\n"
        "  readonly entries: readonly {\n"
        "    readonly kitId: string;\n"
        "    readonly tilesetId: string;\n"
        "    readonly partId: string;\n"
        "    readonly dx: number;\n"
        "    readonly dy: number;\n"
        "    readonly w: number;\n"
        "    readonly h: number;\n"
        "    readonly style: string;\n"
        "    readonly emblem: string;\n"
        "    readonly labels: { readonly ko: string; readonly en: string; readonly ja: string; readonly zh: string };\n"
        "    readonly overlayKits?: Readonly<Record<string, string>>;\n"
        "  }[];\n"
        "};\n"
        "export default data;\n",
        encoding="utf-8",
    )

    by_world: dict[str, int] = {}
    for e in entries:
        by_world[e["tilesetId"]] = by_world.get(e["tilesetId"], 0) + 1
    print(f"Updated {updated_files} Tileset JSONs; wrote {len(entries)} 4-locale signboards across {len(by_world)} worlds:")
    for wid, cnt in sorted(by_world.items()):
        print(f"  {wid:20s}: {cnt:3d} buildings")


if __name__ == "__main__":
    main()
