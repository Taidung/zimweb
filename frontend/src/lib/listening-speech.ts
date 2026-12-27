"use client";

export interface DialogueTurn {
  speaker: string;
  text: string;
}

export type SpeechPlayerState = "idle" | "playing" | "paused";

export interface DialogueSpeechCallbacks {
  onTurnChange?: (index: number, total: number, speaker: string) => void;
  onStateChange?: (state: SpeechPlayerState) => void;
  onComplete?: () => void;
}

const SPEAKER_PITCHES = [1.0, 1.12, 0.9, 1.06];

/**
 * Split a Listening transcript into ordered speaker turns and strip `Speaker:` prefixes
 * so Web Speech Synthesis never reads speaker labels aloud.
 */
export function parseDialogueTurns(transcript: string): DialogueTurn[] {
  const rawLines = (transcript || "").split(/\r?\n/);
  const turns: DialogueTurn[] = [];
  for (const raw of rawLines) {
    const line = raw.trim();
    if (!line) continue;
    const match = line.match(/^([A-Za-zÀ-ỹ0-9.\s]{1,32}):\s+(.+)$/);
    if (match) {
      turns.push({
        speaker: match[1].trim(),
        text: match[2].trim(),
      });
    } else {
      turns.push({
        speaker: "Speaker",
        text: line,
      });
    }
  }
  return turns;
}

function pickEnglishVoices(): SpeechSynthesisVoice[] {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) return [];
  const voices = window.speechSynthesis.getVoices?.() || [];
  const enVoices = voices.filter((v) => v.lang.toLowerCase().startsWith("en"));
  if (enVoices.length === 0) return [];
  const gbFirst = enVoices.filter((v) => v.lang.toLowerCase().startsWith("en-gb"));
  const usNext = enVoices.filter((v) => v.lang.toLowerCase().startsWith("en-us"));
  const rest = enVoices.filter(
    (v) => !v.lang.toLowerCase().startsWith("en-gb") && !v.lang.toLowerCase().startsWith("en-us")
  );
  return [...gbFirst, ...usNext, ...rest];
}

export class DialogueSpeechPlayer {
  private turns: DialogueTurn[] = [];
  private callbacks: DialogueSpeechCallbacks;
  private state: SpeechPlayerState = "idle";
  private runToken = 0;
  private currentIndex = 0;
  private speakerVoiceMap = new Map<string, { pitch: number; voiceIndex: number }>();

  constructor(callbacks: DialogueSpeechCallbacks = {}) {
    this.callbacks = callbacks;
  }

  static isSupported(): boolean {
    return typeof window !== "undefined" && "speechSynthesis" in window && typeof SpeechSynthesisUtterance !== "undefined";
  }

  getState(): SpeechPlayerState {
    return this.state;
  }

  private setState(next: SpeechPlayerState) {
    this.state = next;
    this.callbacks.onStateChange?.(next);
  }

  private buildSpeakerMap(turns: DialogueTurn[]) {
    this.speakerVoiceMap.clear();
    let idx = 0;
    for (const t of turns) {
      if (!this.speakerVoiceMap.has(t.speaker)) {
        this.speakerVoiceMap.set(t.speaker, {
          pitch: SPEAKER_PITCHES[idx % SPEAKER_PITCHES.length],
          voiceIndex: idx,
        });
        idx += 1;
      }
    }
  }

  play(transcript: string, rate: number = 1.0) {
    if (!DialogueSpeechPlayer.isSupported()) {
      this.setState("idle");
      return;
    }
    this.stop();
    this.turns = parseDialogueTurns(transcript);
    if (this.turns.length === 0) {
      this.callbacks.onComplete?.();
      return;
    }
    this.buildSpeakerMap(this.turns);
    this.currentIndex = 0;
    this.runToken += 1;
    const token = this.runToken;
    this.setState("playing");
    this.speakTurn(0, rate, token);
  }

  private speakTurn(index: number, rate: number, token: number) {
    if (token !== this.runToken) return;
    if (index >= this.turns.length) {
      this.setState("idle");
      this.callbacks.onTurnChange?.(this.turns.length, this.turns.length, "");
      this.callbacks.onComplete?.();
      return;
    }
    const turn = this.turns[index];
    this.currentIndex = index;
    this.callbacks.onTurnChange?.(index + 1, this.turns.length, turn.speaker);

    const utter = new SpeechSynthesisUtterance(turn.text);
    const voices = pickEnglishVoices();
    const profile = this.speakerVoiceMap.get(turn.speaker);
    if (voices.length > 0 && profile) {
      const voice = voices[profile.voiceIndex % voices.length];
      utter.voice = voice;
      utter.lang = voice.lang || "en-GB";
    } else {
      utter.lang = "en-GB";
    }
    utter.pitch = profile?.pitch ?? 1.0;
    utter.rate = rate;
    utter.onend = () => {
      if (token !== this.runToken) return;
      this.speakTurn(index + 1, rate, token);
    };
    utter.onerror = () => {
      if (token !== this.runToken) return;
      this.setState("idle");
    };
    window.speechSynthesis.speak(utter);
  }

  pause() {
    if (!DialogueSpeechPlayer.isSupported() || this.state !== "playing") return;
    window.speechSynthesis.pause?.();
    this.setState("paused");
  }

  resume() {
    if (!DialogueSpeechPlayer.isSupported() || this.state !== "paused") return;
    window.speechSynthesis.resume?.();
    this.setState("playing");
  }

  stop() {
    this.runToken += 1;
    if (DialogueSpeechPlayer.isSupported()) {
      window.speechSynthesis.cancel();
    }
    if (this.state !== "idle") {
      this.setState("idle");
    }
    this.currentIndex = 0;
  }
}
