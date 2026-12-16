// player/audio/monsterCrySynth.ts
// 종 ID 해시·원소 타입 음색·진화 단계 음높이로 결정론적 GBA 몬스터 울음소리(0.28~0.52s)를 합성한다.

import { mulberry32 } from "@/util/rng";
import { battleAudioContext } from "@/player/battleSfx";
import { isBattleAudioMuted } from "@/player/battleAudioMute";
import { seMixScale } from "./index";

export interface MonsterCrySpecies {
  readonly id: string;
  readonly types?: readonly string[];
  readonly stage?: number;
}

interface TypeTimbreProfile {
  readonly oscA: OscillatorType;
  readonly oscB: OscillatorType;
  readonly harmonicRatio: number;
  readonly baseHzMin: number;
  readonly baseHzMax: number;
  readonly filterType: BiquadFilterType;
  readonly filterHz: number;
  readonly filterQ: number;
  readonly fmRateHz: number;
  readonly fmDepthHz: number;
  readonly noiseMix: number;
  readonly contour: "roar" | "chirp" | "bubble" | "zap" | "shimmer" | "growl";
}

const DEFAULT_TIMBRE: TypeTimbreProfile = {
  oscA: "sawtooth",
  oscB: "square",
  harmonicRatio: 1.5,
  baseHzMin: 260,
  baseHzMax: 520,
  filterType: "lowpass",
  filterHz: 2100,
  filterQ: 2.2,
  fmRateHz: 18,
  fmDepthHz: 26,
  noiseMix: 0.12,
  contour: "chirp",
};

const TYPE_TIMBRES: Readonly<Record<string, TypeTimbreProfile>> = {
  fire: {
    oscA: "sawtooth", oscB: "square", harmonicRatio: 1.498,
    baseHzMin: 230, baseHzMax: 440, filterType: "lowpass", filterHz: 2300, filterQ: 3.0,
    fmRateHz: 29, fmDepthHz: 42, noiseMix: 0.24, contour: "roar",
  },
  water: {
    oscA: "triangle", oscB: "sine", harmonicRatio: 2.0,
    baseHzMin: 310, baseHzMax: 580, filterType: "bandpass", filterHz: 1450, filterQ: 3.4,
    fmRateHz: 13, fmDepthHz: 55, noiseMix: 0.14, contour: "bubble",
  },
  grass: {
    oscA: "triangle", oscB: "square", harmonicRatio: 1.5,
    baseHzMin: 300, baseHzMax: 560, filterType: "lowpass", filterHz: 1950, filterQ: 1.8,
    fmRateHz: 16, fmDepthHz: 28, noiseMix: 0.08, contour: "chirp",
  },
  electric: {
    oscA: "square", oscB: "sawtooth", harmonicRatio: 2.0,
    baseHzMin: 440, baseHzMax: 780, filterType: "bandpass", filterHz: 2600, filterQ: 2.4,
    fmRateHz: 44, fmDepthHz: 95, noiseMix: 0.10, contour: "zap",
  },
  ice: {
    oscA: "sine", oscB: "triangle", harmonicRatio: 2.76,
    baseHzMin: 480, baseHzMax: 840, filterType: "highpass", filterHz: 620, filterQ: 1.6,
    fmRateHz: 21, fmDepthHz: 34, noiseMix: 0.12, contour: "shimmer",
  },
  flying: {
    oscA: "triangle", oscB: "sawtooth", harmonicRatio: 2.0,
    baseHzMin: 520, baseHzMax: 920, filterType: "bandpass", filterHz: 2350, filterQ: 2.0,
    fmRateHz: 24, fmDepthHz: 65, noiseMix: 0.15, contour: "chirp",
  },
  rock: {
    oscA: "sawtooth", oscB: "square", harmonicRatio: 0.5,
    baseHzMin: 120, baseHzMax: 230, filterType: "lowpass", filterHz: 950, filterQ: 3.6,
    fmRateHz: 34, fmDepthHz: 38, noiseMix: 0.30, contour: "growl",
  },
  ground: {
    oscA: "sawtooth", oscB: "triangle", harmonicRatio: 0.5,
    baseHzMin: 135, baseHzMax: 250, filterType: "lowpass", filterHz: 1100, filterQ: 2.8,
    fmRateHz: 28, fmDepthHz: 32, noiseMix: 0.25, contour: "growl",
  },
  steel: {
    oscA: "square", oscB: "sawtooth", harmonicRatio: 2.41,
    baseHzMin: 210, baseHzMax: 410, filterType: "bandpass", filterHz: 2200, filterQ: 4.2,
    fmRateHz: 38, fmDepthHz: 62, noiseMix: 0.18, contour: "zap",
  },
  psychic: {
    oscA: "sine", oscB: "triangle", harmonicRatio: 1.618,
    baseHzMin: 390, baseHzMax: 720, filterType: "bandpass", filterHz: 1850, filterQ: 3.8,
    fmRateHz: 19, fmDepthHz: 78, noiseMix: 0.05, contour: "shimmer",
  },
  ghost: {
    oscA: "triangle", oscB: "sine", harmonicRatio: 1.414,
    baseHzMin: 290, baseHzMax: 560, filterType: "bandpass", filterHz: 1350, filterQ: 4.5,
    fmRateHz: 11, fmDepthHz: 64, noiseMix: 0.16, contour: "shimmer",
  },
  dark: {
    oscA: "sawtooth", oscB: "square", harmonicRatio: 1.333,
    baseHzMin: 170, baseHzMax: 340, filterType: "lowpass", filterHz: 1450, filterQ: 3.2,
    fmRateHz: 31, fmDepthHz: 46, noiseMix: 0.20, contour: "growl",
  },
  dragon: {
    oscA: "sawtooth", oscB: "sawtooth", harmonicRatio: 1.5,
    baseHzMin: 155, baseHzMax: 310, filterType: "lowpass", filterHz: 1750, filterQ: 3.5,
    fmRateHz: 33, fmDepthHz: 52, noiseMix: 0.26, contour: "roar",
  },
  fairy: {
    oscA: "sine", oscB: "triangle", harmonicRatio: 2.0,
    baseHzMin: 520, baseHzMax: 880, filterType: "lowpass", filterHz: 3400, filterQ: 1.5,
    fmRateHz: 15, fmDepthHz: 44, noiseMix: 0.04, contour: "shimmer",
  },
  bug: {
    oscA: "square", oscB: "sawtooth", harmonicRatio: 1.75,
    baseHzMin: 380, baseHzMax: 680, filterType: "bandpass", filterHz: 2450, filterQ: 3.0,
    fmRateHz: 48, fmDepthHz: 70, noiseMix: 0.14, contour: "zap",
  },
  poison: {
    oscA: "sawtooth", oscB: "square", harmonicRatio: 1.414,
    baseHzMin: 210, baseHzMax: 420, filterType: "bandpass", filterHz: 1550, filterQ: 3.6,
    fmRateHz: 26, fmDepthHz: 54, noiseMix: 0.18, contour: "bubble",
  },
  fighting: {
    oscA: "sawtooth", oscB: "square", harmonicRatio: 1.25,
    baseHzMin: 185, baseHzMax: 360, filterType: "lowpass", filterHz: 1800, filterQ: 2.6,
    fmRateHz: 25, fmDepthHz: 36, noiseMix: 0.22, contour: "roar",
  },
};

const TYPE_ALIASES: Readonly<Record<string, string>> = {
  flame: "fire", ember: "fire", 불: "fire", 불꽃: "fire", 화염: "fire",
  aqua: "water", tide: "water", 물: "water", 수: "water",
  leaf: "grass", nature: "grass", forest: "grass", 풀: "grass", 자연: "grass",
  spark: "electric", volt: "electric", thunder: "electric", 전기: "electric", 번개: "electric",
  frost: "ice", snow: "ice", 얼음: "ice", 빙: "ice",
  wind: "flying", sky: "flying", aero: "flying", 비행: "flying", 바람: "flying",
  stone: "rock", 바위: "rock", 암석: "rock",
  earth: "ground", sand: "ground", 땅: "ground", 대지: "ground",
  metal: "steel", iron: "steel", 강철: "steel", 금속: "steel",
  star: "psychic", astral: "psychic", mind: "psychic", 에스퍼: "psychic", 별: "psychic", 성광: "psychic",
  spirit: "ghost", shadow: "ghost", 고스트: "ghost", 영혼: "ghost",
  night: "dark", 악: "dark", 어둠: "dark",
  wyrm: "dragon", 드래곤: "dragon", 용: "dragon",
  light: "fairy", 페어리: "fairy", 빛: "fairy",
  insect: "bug", 벌레: "bug",
  venom: "poison", 독: "poison",
  brawl: "fighting", 격투: "fighting",
};

function hashSpeciesId(id: string): number {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < id.length; i++) {
    h ^= id.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h || 1;
}

function resolveTypeTimbre(types?: readonly string[]): TypeTimbreProfile {
  if (!types || types.length === 0) return DEFAULT_TIMBRE;
  for (const raw of types) {
    const key = raw.trim().toLowerCase();
    const canonical = TYPE_TIMBRES[key] ? key : TYPE_ALIASES[key];
    if (canonical && TYPE_TIMBRES[canonical]) return TYPE_TIMBRES[canonical];
  }
  return DEFAULT_TIMBRE;
}

function stagePitchMultiplier(stage?: number): number {
  const s = typeof stage === "number" && Number.isFinite(stage) ? Math.round(stage) : 1;
  if (s <= 0) return 1.28;
  if (s === 1) return 1.12;
  if (s === 2) return 0.94;
  return 0.74;
}

function stageDurationBonus(stage?: number): number {
  const s = typeof stage === "number" && Number.isFinite(stage) ? Math.round(stage) : 1;
  if (s <= 1) return -0.02;
  if (s === 2) return 0.03;
  return 0.07;
}

/**
 * 몬스터 종의 고유 울음소리(0.28~0.52s)를 WebAudio 로 결정론적 합성 재생한다.
 * 같은 species.id 는 항상 동일한 억양과 음색을 낸다.
 */
export function playMonsterCry(species: MonsterCrySpecies, volumeScale = 1): void {
  if (isBattleAudioMuted()) return;
  const ac = battleAudioContext();
  if (!ac || ac.state === "closed") return;

  const scale = Number.isFinite(volumeScale) ? Math.max(0, Math.min(2, volumeScale)) : 1;
  const masterLevel = 0.22 * seMixScale() * scale;
  if (masterLevel <= 0.0005) return;

  const rng = mulberry32(hashSpeciesId(species.id || "monster"));
  const profile = resolveTypeTimbre(species.types);
  const pitchMul = stagePitchMultiplier(species.stage);

  // Strict 0.28..0.52s duration envelope
  const duration = Math.max(0.28, Math.min(0.52, 0.30 + rng() * 0.17 + stageDurationBonus(species.stage)));
  const baseHz = Math.max(
    80,
    Math.min(1400, (profile.baseHzMin + rng() * (profile.baseHzMax - profile.baseHzMin)) * pitchMul),
  );
  const midMul = 0.78 + rng() * 0.62;
  const endMul = 0.65 + rng() * 0.70;
  const split = 0.34 + rng() * 0.24;

  try {
    const t0 = ac.currentTime;
    const tMid = t0 + duration * split;
    const tEnd = t0 + duration;

    const filter = ac.createBiquadFilter();
    filter.type = profile.filterType;
    const fStart = Math.max(180, Math.min(6000, profile.filterHz * (0.85 + rng() * 0.3) * Math.sqrt(pitchMul)));
    filter.frequency.setValueAtTime(fStart, t0);
    filter.frequency.exponentialRampToValueAtTime(Math.max(160, fStart * (0.65 + rng() * 0.75)), tEnd);
    filter.Q.setValueAtTime(profile.filterQ, t0);

    const outGain = ac.createGain();
    outGain.gain.setValueAtTime(0.0001, t0);
    outGain.gain.linearRampToValueAtTime(masterLevel, t0 + 0.016);
    // Subtle two-syllable articulation dip in the middle for creature realism
    if (rng() > 0.35) {
      outGain.gain.linearRampToValueAtTime(masterLevel * 0.45, tMid - 0.015);
      outGain.gain.linearRampToValueAtTime(masterLevel * 0.95, tMid + 0.02);
    }
    outGain.gain.setValueAtTime(masterLevel * 0.72, Math.max(t0 + 0.05, tEnd - 0.08));
    outGain.gain.exponentialRampToValueAtTime(0.0001, tEnd);

    filter.connect(outGain);
    outGain.connect(ac.destination);

    // Primary & harmonic oscillators
    const oscA = ac.createOscillator();
    const oscB = ac.createOscillator();
    const gainA = ac.createGain();
    const gainB = ac.createGain();
    oscA.type = profile.oscA;
    oscB.type = profile.oscB;
    gainA.gain.value = 0.68;
    gainB.gain.value = 0.34;

    // Shape 2-syllable pitch contour by elemental character
    const applyContour = (param: AudioParam, mult: number): void => {
      const f0 = baseHz * mult;
      if (profile.contour === "roar" || profile.contour === "growl") {
        param.setValueAtTime(f0 * 1.18, t0);
        param.exponentialRampToValueAtTime(f0 * Math.max(0.75, midMul), tMid);
        param.exponentialRampToValueAtTime(Math.max(55, f0 * 0.62), tEnd);
      } else if (profile.contour === "bubble") {
        param.setValueAtTime(f0 * 0.82, t0);
        param.exponentialRampToValueAtTime(f0 * 1.32, tMid);
        param.exponentialRampToValueAtTime(f0 * (0.95 + rng() * 0.45), tEnd);
      } else if (profile.contour === "zap") {
        param.setValueAtTime(f0 * 1.35, t0);
        param.setValueAtTime(f0 * 0.88, t0 + duration * 0.25);
        param.exponentialRampToValueAtTime(f0 * 1.42, tMid + 0.03);
        param.exponentialRampToValueAtTime(f0 * endMul, tEnd);
      } else if (profile.contour === "shimmer") {
        param.setValueAtTime(f0 * 0.92, t0);
        param.exponentialRampToValueAtTime(f0 * 1.24, tMid);
        param.exponentialRampToValueAtTime(f0 * 1.40, tEnd);
      } else {
        // chirp
        param.setValueAtTime(f0 * 0.95, t0);
        param.exponentialRampToValueAtTime(f0 * Math.max(1.05, midMul * 1.15), tMid);
        param.exponentialRampToValueAtTime(Math.max(80, f0 * endMul), tEnd);
      }
    };

    applyContour(oscA.frequency, 1);
    applyContour(oscB.frequency, profile.harmonicRatio);

    // FM trill / vibrato LFO for organic creature warble
    const lfo = ac.createOscillator();
    const lfoGain = ac.createGain();
    lfo.type = profile.contour === "zap" ? "square" : "sine";
    lfo.frequency.setValueAtTime(profile.fmRateHz * (0.82 + rng() * 0.36), t0);
    lfoGain.gain.setValueAtTime(profile.fmDepthHz * (0.75 + rng() * 0.5) * pitchMul, t0);
    lfo.connect(lfoGain);
    lfoGain.connect(oscA.frequency);
    lfoGain.connect(oscB.frequency);

    oscA.connect(gainA);
    oscB.connect(gainB);
    gainA.connect(filter);
    gainB.connect(filter);

    // Optional filtered breath / roar grit layer
    let noiseSrc: AudioBufferSourceNode | null = null;
    if (profile.noiseMix > 0.03 && typeof ac.createBuffer === "function") {
      const len = Math.max(64, Math.floor(ac.sampleRate * duration));
      const buf = ac.createBuffer(1, len, ac.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < len; i++) data[i] = rng() * 2 - 1;
      noiseSrc = ac.createBufferSource();
      noiseSrc.buffer = buf;
      const noiseGain = ac.createGain();
      noiseGain.gain.setValueAtTime(profile.noiseMix * 0.45, t0);
      noiseGain.gain.exponentialRampToValueAtTime(0.0001, tEnd);
      noiseSrc.connect(noiseGain);
      noiseGain.connect(filter);
      noiseSrc.start(t0);
      noiseSrc.stop(tEnd + 0.02);
    }

    oscA.start(t0);
    oscB.start(t0);
    lfo.start(t0);
    oscA.stop(tEnd + 0.02);
    oscB.stop(tEnd + 0.02);
    lfo.stop(tEnd + 0.02);

    oscA.onended = () => {
      try {
        oscA.disconnect();
        oscB.disconnect();
        lfo.disconnect();
        lfoGain.disconnect();
        noiseSrc?.disconnect();
        gainA.disconnect();
        gainB.disconnect();
        filter.disconnect();
        outGain.disconnect();
      } catch {
        /* already cleaned up */
      }
    };
  } catch {
    // Ignore transient WebAudio errors in headless/restricted environments.
  }
}
