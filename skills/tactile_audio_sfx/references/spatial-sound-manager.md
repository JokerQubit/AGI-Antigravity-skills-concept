# Reference Implementation — `SpatialSoundManager` (TypeScript)

Implementação completa movida de [`../SKILL.md`](../SKILL.md) para leitura sob demanda.

```typescript
// src/lib/spatialSoundManager.ts
export interface SpatialAudioOptions {
  element?: HTMLElement | null;
  coords?: { x: number; y: number };
  volume?: number;                     // 0.0 a 1.0 (default: 0.3 UI / 0.6 critical)
  category?: 'interface' | 'critical'; // -16 LUFS vs -14 LUFS
}

export class SpatialSoundManager {
  private static instance: SpatialSoundManager;
  private ctx: AudioContext | null = null;
  private buffers: Map<string, AudioBuffer> = new Map();
  private dcBlocker: BiquadFilterNode | null = null;
  private masterGain: GainNode | null = null;
  private isMuted = false;

  private constructor() {}

  public static getInstance(): SpatialSoundManager {
    if (!SpatialSoundManager.instance) SpatialSoundManager.instance = new SpatialSoundManager();
    return SpatialSoundManager.instance;
  }

  private initContext(): void {
    if (typeof window === 'undefined') return;
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      if (AudioCtx) this.ctx = new AudioCtx({ latencyHint: 'interactive' });
    }
    if (this.ctx && !this.masterGain) {
      this.masterGain = this.ctx.createGain();
      this.masterGain.gain.setValueAtTime(this.isMuted ? 0 : 1.0, this.ctx.currentTime);
      this.dcBlocker = this.ctx.createBiquadFilter();
      this.dcBlocker.type = 'highpass';
      this.dcBlocker.frequency.setValueAtTime(20, this.ctx.currentTime);
      this.dcBlocker.Q.setValueAtTime(0.7071, this.ctx.currentTime);
      this.dcBlocker.connect(this.masterGain);
      this.masterGain.connect(this.ctx.destination);
      const l = this.ctx.listener;
      if (l.positionX) {
        l.positionX.setValueAtTime(0, this.ctx.currentTime);
        l.positionY.setValueAtTime(0, this.ctx.currentTime);
        l.positionZ.setValueAtTime(0, this.ctx.currentTime);
        l.forwardX.setValueAtTime(0, this.ctx.currentTime);
        l.forwardY.setValueAtTime(0, this.ctx.currentTime);
        l.forwardZ.setValueAtTime(-1, this.ctx.currentTime);
        l.upX.setValueAtTime(0, this.ctx.currentTime);
        l.upY.setValueAtTime(1, this.ctx.currentTime);
        l.upZ.setValueAtTime(0, this.ctx.currentTime);
      }
    }
    if (this.ctx?.state === 'suspended') this.ctx.resume().catch(() => {});
  }

  public async preload(name: string, url: string): Promise<void> {
    if (typeof window === 'undefined' || this.buffers.has(name)) return;
    try {
      this.initContext();
      if (!this.ctx) return;
      const res = await fetch(url);
      if (!res.ok) return;
      this.buffers.set(name, await this.ctx.decodeAudioData(await res.arrayBuffer()));
    } catch {}
  }

  public play(name: string, options: SpatialAudioOptions = {}): void {
    if (this.isMuted) return;
    this.initContext();
    if (!this.ctx || !this.dcBlocker) return;
    const buffer = this.buffers.get(name);
    if (!buffer) return;
    try {
      const now = this.ctx.currentTime;
      const source = this.ctx.createBufferSource();
      source.buffer = buffer;

      const gainNode = this.ctx.createGain();
      const targetGain = Math.max(0.0001, Math.min(1.0, options.volume ?? (options.category === 'critical' ? 0.6 : 0.3)));
      const attack = 0.002;
      const release = 0.003;
      gainNode.gain.setValueAtTime(0.0001, now);
      gainNode.gain.exponentialRampToValueAtTime(targetGain, now + attack);
      gainNode.gain.setValueAtTime(targetGain, Math.max(now + attack, now + buffer.duration - release));
      gainNode.gain.exponentialRampToValueAtTime(0.0001, now + buffer.duration);

      const winW = window.innerWidth || 1920;
      const winH = window.innerHeight || 1080;
      let posX = 0, posY = 0;
      if (options.element) {
        const r = options.element.getBoundingClientRect();
        posX = (r.left + r.width / 2 - winW / 2) / (winW / 2);
        posY = -((r.top + r.height / 2 - winH / 2) / (winH / 2));
      } else if (options.coords) {
        posX = (options.coords.x - winW / 2) / (winW / 2);
        posY = -((options.coords.y - winH / 2) / (winH / 2));
      }

      const panner = this.ctx.createPanner();
      panner.panningModel = 'HRTF';
      panner.distanceModel = 'inverse';
      panner.refDistance = 1.0;
      panner.maxDistance = 10.0;
      panner.rolloffFactor = 0.8;
      panner.coneInnerAngle = 360;
      if (panner.positionX) {
        panner.positionX.setValueAtTime(Math.max(-1, Math.min(1, posX)), now);
        panner.positionY.setValueAtTime(Math.max(-1, Math.min(1, posY)), now);
        panner.positionZ.setValueAtTime(-0.5, now);
      }

      source.connect(gainNode);
      gainNode.connect(panner);
      panner.connect(this.dcBlocker);
      source.start(now);
    } catch {}
  }

  public toggleMute(): boolean {
    this.isMuted = !this.isMuted;
    if (this.masterGain && this.ctx) this.masterGain.gain.setValueAtTime(this.isMuted ? 0 : 1.0, this.ctx.currentTime);
    return this.isMuted;
  }
}

export const spatialSfx = SpatialSoundManager.getInstance();
```
