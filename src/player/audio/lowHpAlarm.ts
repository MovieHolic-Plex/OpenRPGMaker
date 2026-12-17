// player/audio/lowHpAlarm.ts
// 3세대 GBA 몬스터 배틀 감성의 저체력(<20%) 경보음.
// 880Hz → 660Hz 2음 펄스를 1.05초 간격으로 울리되, 5회 울린 뒤 자동 감쇠(정지)해
// 플레이어가 지치지 않게 한다. 체력이 20% 이상으로 회복되거나 전투가 끝나
// syncLowHpAlarm(false) 가 호출되면 다시 무장(re-arm)된다.

import { battleAudioContext } from "@/player/battleSfx";
import { isBattleAudioMuted } from "@/player/battleAudioMute";
import { seMixScale } from "./index";

const INTERVAL_MS = 1050;
const MAX_PULSES_BEFORE_DAMPEN = 5;
const BASE_ALARM_GAIN = 0.085;
const HIGH_TONE_HZ = 880;
const LOW_TONE_HZ = 660;

let timerId: number | null = null;
let pulseCount = 0;
let dampened = false;
let currentVolumeScale = 1;

function clampScale(value: number | undefined): number {
  if (value === undefined || !Number.isFinite(value)) return 1;
  return Math.max(0, Math.min(2, value));
}

function playTwoTonePulse(volumeScale: number, pulseIndex: number): void {
  if (isBattleAudioMuted()) return;
  const ac = battleAudioContext();
  if (!ac || ac.state === "closed") return;

  // Gently soften pulses 4 and 5 so auto-dampening feels natural rather than abrupt.
  const taper = pulseIndex >= MAX_PULSES_BEFORE_DAMPEN - 1 ? 0.55 : pulseIndex === MAX_PULSES_BEFORE_DAMPEN - 2 ? 0.78 : 1;
  const peak = BASE_ALARM_GAIN * seMixScale() * volumeScale * taper;
  if (peak <= 0.0005) return;

  try {
    const t0 = ac.currentTime;
    const filter = ac.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.setValueAtTime(2400, t0);
    filter.Q.setValueAtTime(0.8, t0);
    filter.connect(ac.destination);

    const scheduleNote = (freq: number, offsetSec: number, durSec: number): void => {
      const osc = ac.createOscillator();
      const gain = ac.createGain();
      osc.type = "square";
      osc.frequency.setValueAtTime(freq, t0 + offsetSec);

      gain.gain.setValueAtTime(0.0001, t0 + offsetSec);
      gain.gain.linearRampToValueAtTime(peak, t0 + offsetSec + 0.008);
      gain.gain.setValueAtTime(peak * 0.88, t0 + offsetSec + Math.max(0.012, durSec - 0.02));
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + offsetSec + durSec);

      osc.connect(gain);
      gain.connect(filter);
      osc.start(t0 + offsetSec);
      osc.stop(t0 + offsetSec + durSec + 0.01);
      osc.onended = () => {
        try {
          osc.disconnect();
          gain.disconnect();
        } catch {
          /* already disconnected */
        }
      };
    };

    // Classic clean 2-tone GBA low-HP chirp: A5 (880Hz) -> E5 (660Hz)
    scheduleNote(HIGH_TONE_HZ, 0, 0.072);
    scheduleNote(LOW_TONE_HZ, 0.088, 0.098);
  } catch {
    // Ignore transient WebAudio scheduling errors in restricted environments.
  }
}

function clearTimer(): void {
  if (timerId !== null && typeof window !== "undefined") {
    window.clearInterval(timerId);
  }
  timerId = null;
}

function fireTick(): void {
  if (pulseCount >= MAX_PULSES_BEFORE_DAMPEN) {
    dampened = true;
    clearTimer();
    return;
  }
  playTwoTonePulse(currentVolumeScale, pulseCount);
  pulseCount += 1;
  if (pulseCount >= MAX_PULSES_BEFORE_DAMPEN) {
    dampened = true;
    clearTimer();
  }
}

/** 저체력 2음 경보음을 시작한다. 이미 돌고 있으면 음량 배율만 갱신한다. */
export function startLowHpAlarm(volumeScale = 1): void {
  currentVolumeScale = clampScale(volumeScale);
  if (typeof window === "undefined") return;
  if (timerId !== null) return;
  dampened = false;
  pulseCount = 0;
  fireTick();
  if (!dampened) {
    timerId = window.setInterval(fireTick, INTERVAL_MS);
  }
}

/** 저체력 경보음을 즉시 멈추고 재무장(re-arm)한다. */
export function stopLowHpAlarm(): void {
  clearTimer();
  pulseCount = 0;
  dampened = false;
}

/**
 * 현재 저체력 상태(<20%)에 맞춰 경보음을 동기화한다.
 * - active=false (체력 회복 / 교체 / 전투 종료): 즉시 멈추고 다음 위기를 위해 재무장한다.
 * - active=true: 5회 자동 감쇠 전이면 경보를 울리고, 이미 감쇠됐다면 회복 전까지 조용히 둔다.
 */
export function syncLowHpAlarm(active: boolean, volumeScale = 1): void {
  if (!active) {
    stopLowHpAlarm();
    return;
  }
  currentVolumeScale = clampScale(volumeScale);
  if (dampened || timerId !== null) return;
  startLowHpAlarm(currentVolumeScale);
}
