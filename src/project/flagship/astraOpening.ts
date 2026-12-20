/**
 * 『아스트라 호라이즌』 전용 6컷 GBA 도트 일러스트 오프닝 시퀀스.
 *
 * 구형 타일맵 크롭 배경 대신 전용 240×160 → 480×320 도트 일러스트 6장과
 * 신규 64×64 캐스트 흉상·스타터 스프라이트를 조합해 정통 포켓몬 3세대 결 오프닝을 연출한다.
 */
import { ASTRA_OPENING_SCENE_IDS, astraCastBustId } from "@/assets/astraCast";
import { validateOpeningAnimatic, type AnimaticKey, type AnimaticLayer, type OpeningAnimatic } from "@/project/openingAnimatic";
import type { Project } from "@/project/types";

const STAGE = { width: 480, height: 320 } as const;
const SHOT_MS = 4500;
const MONSTER = 128;
const BUST = 128;

const bg = (resourceId: string): AnimaticLayer => ({
  id: "bg",
  kind: "image",
  role: "background",
  resourceId,
  sampling: "nearest",
  x: 0,
  y: 0,
  width: STAGE.width,
  height: STAGE.height,
});

const wrapShot = (
  layers: AnimaticLayer[],
  camera?: OpeningAnimatic["camera"],
  audioCues: OpeningAnimatic["audioCues"] = [],
): OpeningAnimatic => ({
  width: STAGE.width,
  height: STAGE.height,
  background: "#0d1a2c",
  upscale: "nearest",
  layers,
  ...(camera ? { camera } : {}),
  transition: { kind: "fade", durationMs: 360 },
  ...(audioCues.length ? { audioCues } : {}),
});

export function buildAstraOpening(project: Project, musicResourceId?: string): void {
  const species = project.database.monsterSpecies ?? [];
  const starters = ["grass", "fire", "water"].flatMap((type) => {
    const s = species.find((row) => row.types?.includes(type));
    const front = s?.graphic.monsterResourceId;
    return s && front ? [{ front, name: s.name }] : [];
  });

  // 1. 아스트라 제도의 아침 (황금 일출 일러스트 + 햇살 입자)
  const dawn = wrapShot(
    [
      bg(ASTRA_OPENING_SCENE_IDS.dawn),
      {
        id: "sun-motes",
        kind: "particles",
        role: "effect",
        space: "screen",
        color: "#fff4b8",
        blend: "lighter",
        x: 20,
        y: 12,
        width: 440,
        height: 190,
        opacity: 0.72,
        particles: { preset: "sparks", count: 28, seed: 11, speed: 9, size: 1.6 },
      },
    ],
    { keys: { x: [{ atMs: 0, value: 232 }, { atMs: SHOT_MS, value: 248, ease: "ease-in-out" }], y: [{ atMs: 0, value: 162 }, { atMs: SHOT_MS, value: 158, ease: "ease-in-out" }], zoom: [{ atMs: 0, value: 1.04 }, { atMs: SHOT_MS, value: 1, ease: "ease-out" }] } },
  );

  // 2. 한별 박사의 환영 (연구소 일러스트 + 신규 한별 박사 64x64 흉상)
  const welcome = wrapShot(
    [
      bg(ASTRA_OPENING_SCENE_IDS.welcome),
      {
        id: "dim",
        kind: "shape",
        shape: "rect",
        role: "effect",
        space: "screen",
        color: "#0b1a2a",
        opacity: 0.22,
        x: 0,
        y: 0,
        width: STAGE.width,
        height: STAGE.height,
      },
      {
        id: "prof-shadow",
        kind: "shape",
        shape: "ellipse",
        role: "prop",
        space: "screen",
        color: "#0b1420",
        x: 176,
        y: 212,
        width: 128,
        height: 18,
        opacity: 0.34,
      },
      {
        id: "prof-bust",
        kind: "image",
        role: "actor",
        space: "screen",
        resourceId: astraCastBustId("professor", "happy"),
        sampling: "nearest",
        x: 240,
        y: 222,
        width: BUST,
        height: BUST,
        anchorX: 0.5,
        anchorY: 1,
        keys: {
          y: [{ atMs: 0, value: 244 }, { atMs: 420, value: 222, ease: "ease-out" }],
          opacity: [{ atMs: 0, value: 0 }, { atMs: 320, value: 1 }],
        },
      },
      {
        id: "prof-heart",
        kind: "emote",
        role: "effect",
        space: "screen",
        x: 292,
        y: 96,
        width: 32,
        height: 32,
        startMs: 680,
        endMs: 3600,
        emote: { preset: "heart", tail: "down", popMs: 160 },
      },
    ],
    undefined,
    [{ id: "hello", resourceId: "cc0-sound-monster-ui-confirm", atMs: 680, durationMs: 400, volume: 0.45 }],
  );

  // 3. 캡슐 공개 (테라스 일러스트 + 깔끔한 도트 캡슐 포물선 + 첫 파트너 등장)
  const throwAt = 460;
  const hitAt = 1100;
  const popAt = hitAt + 60;
  const foot = 228;
  const landX = 240;
  const arcX: AnimaticKey[] = [{ atMs: throwAt, value: 112 }, { atMs: hitAt, value: landX - 8, ease: "linear" }];
  const arcY: AnimaticKey[] = [
    { atMs: throwAt, value: 160 },
    { atMs: Math.round((throwAt + hitAt) / 2), value: 78, ease: "ease-out" },
    { atMs: hitAt, value: foot - 24, ease: "ease-in" },
  ];
  const capsule = wrapShot(
    [
      bg(ASTRA_OPENING_SCENE_IDS.capsule),
      { id: "cap-ring", kind: "shape", shape: "ellipse", role: "effect", space: "screen", color: "#241e34", x: 0, y: 0, width: 18, height: 18, startMs: throwAt, endMs: hitAt + 40, keys: { x: arcX, y: arcY } },
      { id: "cap-red", kind: "shape", shape: "ellipse", role: "effect", space: "screen", color: "#e04038", x: 0, y: 0, width: 14, height: 14, startMs: throwAt, endMs: hitAt + 40, keys: { x: arcX.map((k) => ({ ...k, value: k.value + 2 })), y: arcY.map((k) => ({ ...k, value: k.value + 2 })) } },
      { id: "cap-core", kind: "shape", shape: "ellipse", role: "effect", space: "screen", color: "#f8f8f0", x: 0, y: 0, width: 6, height: 6, startMs: throwAt, endMs: hitAt + 40, keys: { x: arcX.map((k) => ({ ...k, value: k.value + 6 })), y: arcY.map((k) => ({ ...k, value: k.value + 6 })) } },
      { id: "burst-flash", kind: "shape", shape: "rect", role: "effect", space: "screen", color: "#ffffff", x: 0, y: 0, width: STAGE.width, height: STAGE.height, startMs: hitAt, endMs: hitAt + 260, keys: { opacity: [{ atMs: hitAt, value: 0.72 }, { atMs: hitAt + 260, value: 0, ease: "ease-out" }] } },
      { id: "burst-sparks", kind: "particles", role: "effect", space: "screen", color: "#fff3a0", blend: "lighter", x: landX - 90, y: foot - 140, width: 180, height: 140, startMs: hitAt, endMs: hitAt + 1600, particles: { preset: "sparks", count: 28, seed: 33, speed: 24, size: 1.8 }, keys: { opacity: [{ atMs: hitAt, value: 1 }, { atMs: hitAt + 1600, value: 0, ease: "ease-in" }] } },
      ...(starters[0]
        ? [
            { id: "st0-shadow", kind: "shape" as const, shape: "ellipse" as const, role: "prop" as const, space: "screen" as const, color: "#0b1420", x: landX - 42, y: foot - 10, width: 84, height: 14, startMs: popAt + 240, opacity: 0.34 },
            {
              id: "st0",
              kind: "image" as const,
              role: "actor" as const,
              characterRole: "monster" as const,
              space: "screen" as const,
              resourceId: starters[0].front,
              sampling: "nearest" as const,
              x: landX,
              y: foot,
              width: MONSTER,
              height: MONSTER,
              anchorX: 0.5,
              anchorY: 1,
              startMs: popAt,
              keys: {
                y: [{ atMs: popAt, value: foot }, { atMs: popAt + 200, value: foot - 34, ease: "ease-out" as const }, { atMs: popAt + 380, value: foot, ease: "ease-in" as const }],
                scaleX: [{ atMs: popAt, value: 0.25 }, { atMs: popAt + 200, value: 0.96 }, { atMs: popAt + 380, value: 1.16, ease: "ease-out" as const }, { atMs: popAt + 540, value: 1, ease: "ease-in-out" as const }],
                scaleY: [{ atMs: popAt, value: 0.25 }, { atMs: popAt + 200, value: 1.1 }, { atMs: popAt + 380, value: 0.84, ease: "ease-out" as const }, { atMs: popAt + 540, value: 1, ease: "ease-in-out" as const }],
              },
            },
            { id: "st0-heart", kind: "emote" as const, role: "effect" as const, space: "screen" as const, x: landX + 36, y: foot - MONSTER + 6, width: 32, height: 32, startMs: popAt + 580, endMs: 4300, emote: { preset: "heart" as const, tail: "down" as const, popMs: 160 } },
          ]
        : []),
    ],
    undefined,
    [
      { id: "throw", resourceId: "cc0-sound-monster-ball-throw", atMs: throwAt, durationMs: 600, volume: 0.5 },
      { id: "pop", resourceId: "cc0-sound-monster-ball-break", atMs: hitAt, durationMs: 700, volume: 0.55 },
      { id: "cry", resourceId: "cc0-se-ors-creature-misc-01", atMs: popAt + 360, durationMs: 900, volume: 0.5 },
    ],
  );

  // 4. 스타터 3인방 무대 (정원 무대 일러스트 + 신규 스타터 3종 도약 등장)
  const gap = 20;
  const left = (STAGE.width - starters.length * MONSTER - Math.max(0, starters.length - 1) * gap) / 2;
  const restFoot = 212;
  const colors = ["#9cff7a", "#ffb050", "#7ad8ff"];
  const stageLeaps = starters.flatMap((st, i): AnimaticLayer[] => {
    const x = left + i * (MONSTER + gap);
    const cx = x + MONSTER / 2;
    const at = 280 + i * 420;
    const land = at + 480;
    return [
      { id: `sp-${i}`, kind: "particles", role: "effect", space: "screen", color: colors[i % 3]!, blend: "lighter", x: x - 8, y: restFoot - MONSTER - 10, width: MONSTER + 16, height: MONSTER + 16, startMs: at, endMs: land + 1300, particles: { preset: "sparks", count: 20, seed: 70 + i, speed: 20, size: 1.6 }, keys: { opacity: [{ atMs: at, value: 1 }, { atMs: land + 1300, value: 0, ease: "ease-in" }] } },
      { id: `sh-${i}`, kind: "shape", shape: "ellipse", role: "prop", space: "screen", color: "#0b1420", x: x + 22, y: restFoot - 10, width: MONSTER - 44, height: 12, startMs: land, opacity: 0.34 },
      {
        id: `mon-${i}`,
        kind: "image",
        role: "actor",
        characterRole: "monster",
        space: "screen",
        resourceId: st.front,
        sampling: "nearest",
        x: cx,
        y: restFoot,
        width: MONSTER,
        height: MONSTER,
        anchorX: 0.5,
        anchorY: 1,
        startMs: at,
        keys: {
          y: [{ atMs: at, value: STAGE.height + 40 }, { atMs: at + 280, value: restFoot - 28, ease: "ease-out" }, { atMs: land, value: restFoot, ease: "ease-in" }],
          scaleX: [{ atMs: at, value: 0.6 }, { atMs: land, value: 1 }, { atMs: land + 80, value: 1.15, ease: "ease-out" }, { atMs: land + 220, value: 1 }],
          scaleY: [{ atMs: at, value: 0.6 }, { atMs: land, value: 1 }, { atMs: land + 80, value: 0.85, ease: "ease-out" }, { atMs: land + 220, value: 1 }],
        },
      },
      {
        id: `nm-${i}`,
        kind: "text",
        role: "credit",
        space: "screen",
        text: st.name,
        color: "#fff6d8",
        x,
        y: restFoot + 4,
        width: MONSTER,
        height: 22,
        startMs: land + 100,
        typography: { fontSize: 15, weight: 800, align: "center" },
        keys: { opacity: [{ atMs: land + 100, value: 0 }, { atMs: land + 300, value: 1 }] },
      },
    ];
  });
  const stage = wrapShot(
    [
      bg(ASTRA_OPENING_SCENE_IDS.stage),
      { id: "stage-dim", kind: "shape", shape: "rect", role: "effect", space: "screen", color: "#0b1420", opacity: 0.28, x: 0, y: 0, width: STAGE.width, height: STAGE.height },
      ...stageLeaps,
    ],
    undefined,
    starters.map((_, i) => ({ id: `land-${i}`, resourceId: `cc0-se-ors-creature-misc-0${i + 1}`, atMs: 760 + i * 420, durationMs: 800, volume: 0.45 })),
  );

  // 5. 체육관 도전 & 라이벌 (솔바람 체육관 아레나 일러스트 + 신규 나루 vs 유림 흉상)
  const gym = wrapShot(
    [
      bg(ASTRA_OPENING_SCENE_IDS.gym),
      { id: "gym-dim", kind: "shape", shape: "rect", role: "effect", space: "screen", color: "#0b1420", opacity: 0.24, x: 0, y: 0, width: STAGE.width, height: STAGE.height },
      {
        id: "naru-bust",
        kind: "image",
        role: "actor",
        space: "screen",
        resourceId: astraCastBustId("naru", "happy"),
        sampling: "nearest",
        x: 126,
        y: 224,
        width: BUST,
        height: BUST,
        anchorX: 0.5,
        anchorY: 1,
        keys: { x: [{ atMs: 0, value: 40 }, { atMs: 520, value: 126, ease: "ease-out" }], opacity: [{ atMs: 0, value: 0 }, { atMs: 360, value: 1 }] },
      },
      {
        id: "yurim-bust",
        kind: "image",
        role: "actor",
        space: "screen",
        resourceId: astraCastBustId("yurim", "base"),
        sampling: "nearest",
        x: 354,
        y: 224,
        width: BUST,
        height: BUST,
        anchorX: 0.5,
        anchorY: 1,
        keys: { x: [{ atMs: 0, value: 440 }, { atMs: 520, value: 354, ease: "ease-out" }], opacity: [{ atMs: 0, value: 0 }, { atMs: 360, value: 1 }] },
      },
      {
        id: "vs",
        kind: "text",
        role: "effect",
        space: "screen",
        text: "VS",
        color: "#ffd23f",
        x: 0,
        y: 128,
        width: STAGE.width,
        height: 54,
        startMs: 540,
        typography: { fontSize: 44, weight: 900, align: "center" },
        keys: { opacity: [{ atMs: 540, value: 0 }, { atMs: 740, value: 1 }] },
      },
    ],
    undefined,
    [{ id: "vs-se", resourceId: "cc0-se-orp-battle-swing", atMs: 540, durationMs: 500, volume: 0.4 }],
  );

  // 6. 물결항구의 아침 출발 (항구 마을 일러스트 + 신규 주인공 흉상)
  const town = wrapShot(
    [
      bg(ASTRA_OPENING_SCENE_IDS.town),
      { id: "town-motes", kind: "particles", role: "effect", space: "screen", color: "#fff8cc", blend: "lighter", x: 0, y: 0, width: STAGE.width, height: 180, opacity: 0.6, particles: { preset: "sparks", count: 22, seed: 88, speed: 10, size: 1.5 } },
      {
        id: "hero-bust",
        kind: "image",
        role: "actor",
        space: "screen",
        resourceId: astraCastBustId("hero", "happy"),
        sampling: "nearest",
        x: 240,
        y: 224,
        width: BUST,
        height: BUST,
        anchorX: 0.5,
        anchorY: 1,
        keys: { y: [{ atMs: 0, value: 246 }, { atMs: 480, value: 224, ease: "ease-out" }], opacity: [{ atMs: 0, value: 0 }, { atMs: 340, value: 1 }] },
      },
    ],
    { keys: { x: [{ atMs: 0, value: 234 }, { atMs: SHOT_MS, value: 246, ease: "ease-in-out" }], y: [{ atMs: 0, value: 160 }, { atMs: SHOT_MS, value: 160 }], zoom: [{ atMs: 0, value: 1.03 }, { atMs: SHOT_MS, value: 1, ease: "ease-out" }] } },
  );

  const pages = [
    { id: "ah_op_dawn", composition: dawn, text: "안녕! 아스트라 제도에 온 걸 환영해!\n바다와 바람이 가득한 이곳은 몬스터들의 천국이야." },
    { id: "ah_op_welcome", composition: welcome, text: "나는 한별 박사!\n다들 그냥 박사님이라고 부르니까 편하게 불러." },
    { id: "ah_op_capsule", composition: capsule, text: "이 섬에는 아주 신기한 몬스터들이 잔뜩 살고 있어.\n같이 여행도 하고, 배틀도 하며 최고의 파트너가 되지!" },
    { id: "ah_op_stage", composition: stage, text: "토리프, 숯꼬미, 아가핀…\n연구소 탁자 위에서 벌써 네 파트너가 기다리고 있어." },
    { id: "ah_op_gym", composition: gym, text: "솔바람 체육관 배지도 따고, 요즘 수상한 녀석들도 혼내 주고!\n네만의 모험이 지금 바로 시작될 거야." },
    { id: "ah_op_town", composition: town, text: "자, 물결항구의 아침이야!\n늦잠 그만 자고 얼른 한별 연구소로 뛰어와!" },
  ];

  const scenes = pages.map((page) => {
    validateOpeningAnimatic(page.composition, SHOT_MS, `astraOpening.${page.id}`);
    return { id: page.id, kind: "animatic" as const, composition: page.composition, durationMs: SHOT_MS, narration: page.text };
  });

  project.system.opening = {
    enabled: true,
    skippable: true,
    scenes,
    ...(musicResourceId ? { musicResourceId } : {}),
  };
  delete project.meta.oprnOpeningBook;
}
