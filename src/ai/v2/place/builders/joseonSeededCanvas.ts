// 조선 칩셋 풀(pool:joseon_baram)용 시드 기반 야외 캔버스 배치 생성기 —
// 테마 낱말 없는 「마을 만들어 줘」에서 조선 칩셋이 뽑혔을 때도 고정 스냅샷(joseon-v20-64x56)을 복붙하지 않고
// 시드마다 다른 4가지 구도(강변 농촌 · 장터 삼거리 · 산사 산촌 · 성곽 양반촌) + 건물/소품 변주를 lay_village_canvas 로 짓는다.
import type { VillageCanvasLayout } from "@/editor/tools/villageCanvas";

function mulberry32(seed: number): () => number {
  let s = (seed >>> 0) || 1;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function pick<T>(rng: () => number, items: readonly T[]): T {
  return items[Math.floor(rng() * items.length)]!;
}

export type JoseonPoolArchetype = "riverside-hamlet" | "market-crossroads" | "temple-mountain" | "walled-town";

export function joseonSeededVillageCanvas(seed: number): { readonly archetype: JoseonPoolArchetype; readonly canvas: VillageCanvasLayout } {
  const rng = mulberry32(seed ^ 0x4a534e31);
  const archetypes: readonly JoseonPoolArchetype[] = [
    "riverside-hamlet",
    "market-crossroads",
    "temple-mountain",
    "walled-town",
  ];
  const archetype = archetypes[Math.abs(seed) % archetypes.length]!;

  const thatchSmall = ["jb-thatch_house_4", "jb-thatch_house_3", "jb-thatch_gotgan"] as const;
  const thatchMed = ["jb-thatch_house_6", "jb-thatch_house_5", "jb-thatch_jumak"] as const;
  const giwaMed = ["jb-giwa_house_6", "jb-giwa_house_5", "jb-giwa_house_4"] as const;
  const scatterSeed = (Math.abs(seed) % 8999) + 1;

  if (archetype === "riverside-hamlet") {
    const riverX = 25 + Math.floor(rng() * 4);
    const bridgeY = 17 + Math.floor(rng() * 3);
    const roadY = bridgeY + 1;
    return {
      archetype,
      canvas: {
        tilesetId: "joseon_baram",
        width: 52,
        height: 40,
        baseMaterial: "조선 풀",
        surfaces: [
          {
            material: "조선 강·연못",
            paths: [{ points: [{ x: riverX + 1, y: 0 }, { x: riverX, y: 12 }, { x: riverX, y: 26 }, { x: riverX + 2, y: 39 }], width: 3 }],
          },
          {
            material: "조선 모 논",
            rects: [
              { x: 5, y: 28, w: 12, h: 6 },
              { x: riverX + 8, y: 29, w: 11, h: 5 },
            ],
            organic: true,
          },
          {
            material: "조선 마당 (4변형)",
            rects: [
              { x: 6, y: 9, w: 15, h: 12 },
              { x: riverX + 6, y: 9, w: 15, h: 12 },
            ],
            organic: true,
            feather: 1,
          },
          {
            material: "조선 흙길 (4변형)",
            paths: [
              { points: [{ x: 0, y: roadY }, { x: 14, y: roadY }, { x: riverX - 1, y: roadY }], width: 3 },
              { points: [{ x: riverX + 4, y: roadY }, { x: 38, y: roadY }, { x: 51, y: roadY }], width: 3 },
              { points: [{ x: 14, y: 0 }, { x: 14, y: roadY }, { x: 18, y: 26 }, { x: 20, y: 39 }], width: 3 },
              { points: [{ x: riverX + 12, y: 12 }, { x: riverX + 12, y: roadY }, { x: riverX + 12, y: 27 }], width: 2 },
            ],
          },
        ],
        bridges: [{ x: riverX - 1, y: bridgeY, kitId: "jb-bridge" }],
        buildings: [
          { kitId: "jb-thatch_jumak", x: 6, y: 10, label: "강변 주막" },
          { kitId: pick(rng, thatchSmall), x: 16, y: 10, label: "농가" },
          { kitId: pick(rng, giwaMed), x: riverX + 7, y: 10, label: "촌장 댁" },
          { kitId: "jb-giwa_seodang", x: riverX + 16, y: 11, label: "마을 서당" },
          { kitId: pick(rng, thatchMed), x: 6, y: 21, label: "초가집" },
          { kitId: pick(rng, thatchSmall), x: riverX + 7, y: 22, label: "강가 집" },
        ],
        stamps: [
          { kitId: "jb-waterwheel", x: riverX - 4, y: 7 },
          { kitId: "jb-well", x: 18, y: 21 },
          { kitId: "jb-pyeongsang", x: 15, y: 16 },
          { kitId: "jb-jangdokdae", x: riverX + 15, y: 17 },
          { kitId: "jb-seonangdang", x: 15, y: 33 },
          { kitId: "jb-jangseung_m", x: 22, y: 35 },
          { kitId: "jb-jangseung_f", x: 17, y: 35 },
        ],
        scatter: [
          { kitIds: ["jb-zelkova_a", "jb-zelkova_b", "jb-pine_a", "jb-bush_a"], region: "border", borderDepth: 4, density: 0.34, seed: scatterSeed },
          { kitIds: ["jb-willow", "jb-bush_b"], region: "rects", rects: [{ x: riverX - 5, y: 25, w: 4, h: 10 }, { x: riverX + 4, y: 4, w: 4, h: 6 }], density: 0.3, seed: scatterSeed + 17 },
        ],
      },
    };
  }

  if (archetype === "market-crossroads") {
    const cx = 26 + (Math.floor(rng() * 3) - 1);
    const cy = 20 + (Math.floor(rng() * 3) - 1);
    return {
      archetype,
      canvas: {
        tilesetId: "joseon_baram",
        width: 54,
        height: 42,
        baseMaterial: "조선 풀",
        surfaces: [
          {
            material: "조선 강·연못",
            ellipses: [{ x: 40, y: 6, w: 8, h: 6 }],
            organic: true,
          },
          {
            material: "조선 마당 (4변형)",
            rects: [{ x: cx - 10, y: cy - 6, w: 20, h: 13 }],
            organic: true,
            feather: 1,
          },
          {
            material: "조선 흙길 (4변형)",
            paths: [
              { points: [{ x: 0, y: cy }, { x: cx, y: cy }, { x: 53, y: cy }], width: 3 },
              { points: [{ x: cx, y: 0 }, { x: cx, y: cy }, { x: cx, y: 41 }], width: 3 },
              { points: [{ x: 10, y: 12 }, { x: 10, y: cy }, { x: 10, y: 30 }], width: 2 },
              { points: [{ x: 42, y: 14 }, { x: 42, y: cy }, { x: 42, y: 31 }], width: 2 },
            ],
          },
        ],
        buildings: [
          { kitId: "jb-gwanah_7", x: cx - 12, y: 7, label: "마을 관아" },
          { kitId: "jb-gn_g2_inn_6", x: cx + 4, y: 5, label: "큰 주막 객잔" },
          { kitId: pick(rng, giwaMed), x: 6, y: 13, label: "포목상 기와집" },
          { kitId: "jb-thatch_smithy", x: 38, y: 13, label: "대장간" },
          { kitId: "jb-thatch_jumak", x: 6, y: 24, label: "장터 주막" },
          { kitId: pick(rng, thatchMed), x: 16, y: 26, label: "민가" },
          { kitId: pick(rng, giwaMed), x: 35, y: 25, label: "약방 기와집" },
        ],
        stamps: [
          { kitId: "jb-market_stall", x: cx - 7, y: cy - 4 },
          { kitId: "jb-market_stall_cloth", x: cx - 3, y: cy - 4 },
          { kitId: "jb-market_stall_pots", x: cx + 3, y: cy - 4 },
          { kitId: "jb-well", x: cx - 2, y: cy + 3 },
          { kitId: "jb-pyeongsang", x: cx + 4, y: cy + 3 },
          { kitId: "jb-lantern", x: cx - 4, y: cy - 1 },
          { kitId: "jb-lantern", x: cx + 3, y: cy - 1 },
        ],
        scatter: [
          { kitIds: ["jb-zelkova_a", "jb-pine_a", "jb-pine_b", "jb-bush_a"], region: "border", borderDepth: 4, density: 0.35, seed: scatterSeed },
        ],
      },
    };
  }

  if (archetype === "temple-mountain") {
    return {
      archetype,
      canvas: {
        tilesetId: "joseon_baram",
        width: 50,
        height: 40,
        baseMaterial: "사냥터 숲 바닥(낙엽)",
        surfaces: [
          {
            material: "조선 풀",
            ellipses: [
              { x: 10, y: 14, w: 30, h: 20 },
              { x: 16, y: 5, w: 18, h: 12 },
            ],
            organic: true,
            feather: 1,
          },
          {
            material: "조선 강·연못",
            ellipses: [{ x: 34, y: 24, w: 8, h: 6 }],
            organic: true,
          },
          {
            material: "조선 마당 (4변형)",
            rects: [
              { x: 17, y: 7, w: 16, h: 9 },
              { x: 10, y: 19, w: 22, h: 11 },
            ],
            organic: true,
          },
          {
            material: "사냥터 짐승길",
            paths: [
              { points: [{ x: 24, y: 39 }, { x: 24, y: 28 }, { x: 24, y: 14 }], width: 3 },
              { points: [{ x: 0, y: 25 }, { x: 14, y: 25 }, { x: 24, y: 27 }, { x: 33, y: 27 }], width: 2 },
            ],
          },
        ],
        buildings: [
          { kitId: "jb-ogv2-tpl-buddha-shrine", x: 23, y: 6, label: "산사 대웅전" },
          { kitId: "jb-ogv2-tpl-bell-pavilion", x: 16, y: 7, label: "범종각" },
          { kitId: "jb-ogv2-tpl-pagoda5", x: 30, y: 7, label: "오층석탑" },
          { kitId: "jb-ogv2-tpl-iljumun", x: 22, y: 15, label: "일주문" },
          { kitId: "jb-ogv2-mtn-shingle-hut", x: 9, y: 18, label: "산촌 너와집" },
          { kitId: "jb-thatch_jumak", x: 9, y: 27, label: "고갯길 주막" },
          { kitId: "jb-ogv2-mtn-post-stable", x: 28, y: 18, label: "산촌 역참" },
          { kitId: pick(rng, thatchSmall), x: 28, y: 30, label: "약초꾼 집" },
        ],
        stamps: [
          { kitId: "jb-ogv2-mtn-charcoal-kiln", x: 4, y: 22 },
          { kitId: "jb-well", x: 18, y: 24 },
          { kitId: "jb-seonangdang", x: 20, y: 34 },
          { kitId: "jb-jangseung_m", x: 27, y: 35 },
          { kitId: "jb-jangseung_f", x: 21, y: 36 },
        ],
        scatter: [
          { kitIds: ["jb-pine_a", "jb-pine_b", "jb-zelkova_b", "jb-bamboo_grove", "jb-bush_a"], region: "border", borderDepth: 5, density: 0.42, seed: scatterSeed },
        ],
      },
    };
  }

  // walled-town (소규모 조선 읍성)
  return {
    archetype,
    canvas: {
      tilesetId: "joseon_baram",
      width: 56,
      height: 46,
      baseMaterial: "조선 풀",
      surfaces: [
        {
          material: "국내성 해자·못 (푸른 물)",
          ellipses: [{ x: 38, y: 10, w: 8, h: 6 }],
          organic: true,
        },
        {
          material: "궁궐 마당",
          rects: [{ x: 18, y: 9, w: 18, h: 10 }],
        },
        {
          material: "국내성 석판 길",
          paths: [
            { points: [{ x: 27, y: 45 }, { x: 27, y: 24 }, { x: 27, y: 15 }], width: 3 },
            { points: [{ x: 10, y: 24 }, { x: 27, y: 24 }, { x: 45, y: 24 }], width: 3 },
            { points: [{ x: 14, y: 24 }, { x: 14, y: 32 }, { x: 22, y: 32 }], width: 2 },
            { points: [{ x: 37, y: 24 }, { x: 37, y: 32 }, { x: 32, y: 32 }], width: 2 },
          ],
        },
      ],
      wallRings: [
        { x: 6, y: 4, w: 44, h: 36, style: "fort", gate: { x: 24, kitId: "jb-gungnae_gate_great_8" } },
      ],
      buildings: [
        { kitId: "jb-gwanah_7", x: 22, y: 10, label: "읍성 동헌" },
        { kitId: "jb-giwa_seodang", x: 11, y: 10, label: "향교 서당" },
        { kitId: "jb-pavilion_5", x: 38, y: 16, label: "연못 정자" },
        { kitId: "jb-gn_l_giwa_6", x: 10, y: 17, label: "양반 가옥" },
        { kitId: pick(rng, giwaMed), x: 10, y: 26, label: "기와집" },
        { kitId: "jb-thatch_jumak", x: 34, y: 26, label: "성안 주막" },
      ],
      stamps: [
        { kitId: "jb-market_stall_cloth", x: 20, y: 27 },
        { kitId: "jb-market_stall", x: 30, y: 20 },
        { kitId: "jb-well", x: 23, y: 20 },
        { kitId: "jb-lantern", x: 25, y: 40 },
        { kitId: "jb-lantern", x: 30, y: 40 },
      ],
      scatter: [
        { kitIds: ["jb-pine_a", "jb-zelkova_a", "jb-bush_a", "jb-bush_b"], region: "border", borderDepth: 4, density: 0.34, seed: scatterSeed },
      ],
    },
  };
}
