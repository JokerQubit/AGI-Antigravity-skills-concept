---
name: tactile_audio_sfx
version: 6.0.0
description: "Use when adding sound effects, tactile click/hover/confirmation audio, Web Audio API managers, or spatial UI audio to any web app or game. Bans synthesized oscillator/math audio (OscillatorNode, Math.sin), mandates real acoustic Foley via scripts/sfx_tool.py (YouTube surgical slicing & Freesound CC0), differential EBU R128 LUFS normalization (-16 UI / -14 critical), SFM spectral anti-fraud verification, sub-5ms anti-click envelopes, 20Hz DC blocker, and 3D viewport HRTF PannerNode spatialization."
---

# Tactile Audio Engineering: Real Acoustic Foley & Spatial HRTF — Hyper-Cortex v6.0

Playbook para aquisição, processamento espectral e reprodução espacial de SFX físicos reais. A implementação completa do `SpatialSoundManager` (TypeScript) reside em [`references/spatial-sound-manager.md`](references/spatial-sound-manager.md) (leia sob demanda).

> **Escopo & Roteamento v6.0:** Aplicável a qualquer adição de feedback sonoro. Para verificação final no Chrome real, acione `browser_visual_reasoning` e `forensic_adversarial_auditor`.
> - **Implementação de Assets & Manager TS:** **Helium Medium** (`gemini-helium-medium`, padrão) ou **Helium XHigh** (`gemini-helium-xhigh`, último caso)
> - **Auditoria Acústica/Espectral & Console:** **Gemini 4 Neon Medium** (`gemini-4-neon-medium`)

## 1. Banimento de Síntese
- Proibido `OscillatorNode`, `createOscillator`, `PeriodicWave` ou loops com `Math.sin` em buffers de áudio.
- Usar exclusivamente gravações acústicas reais (Freesound CC0 ou slicing cirúrgico).

## 2. Pipeline `sfx_tool.py`
> Script canônico: `~/.gemini/config/plugins/agi-research/scripts/sfx_tool.py` (Windows: `%USERPROFILE%\.gemini\config\plugins\agi-research\scripts\sfx_tool.py`).

- **YouTube slice:** `python <sfx_tool.py> slice-youtube "<url>" --start "00:01.200" --end "00:01.600" --profile interface|critical -o public/sfx/<nome>.wav`
- **Freesound CC0:** `search "<query>" --max-duration 1.0 --provider freesound` → `download <ID> --output public/sfx/<nome>.wav`
- **Normalização LUFS:** `--profile interface` (`-16.0 LUFS`, True Peak `-1.5 dBTP`) | `--profile critical` (`-14.0 LUFS`, True Peak `-1.0 dBTP`).
- **Anti-fraude espectral (`verify-acoustic`):** rejeitar `SFM > 0.85` (ruído branco sintético) e `SFM < 0.001` (tom senoidal puro).

## 3. Regras de Reprodução Espacial & Convivência
- Pré-decodificar `AudioBuffer` antes do clique (latência sub-16ms; nunca `new Audio()` no evento).
- Envelope anti-click: ataque `2ms`, release `3ms` ($\le 5\text{ms}$).
- DC blocker Butterworth `20Hz` (`Q = 0.7071`) antes do `masterGain`.
- `PannerNode` com `panningModel = 'HRTF'`, `distanceModel = 'inverse'`, `refDistance = 1.0`, `maxDistance = 10.0`, `rolloffFactor = 0.8`, projetando `(x, y)` normalizados da viewport em `[-1, 1]` e `z = -0.5`.
- Volume UI `0.2–0.4`; mute global efetivo; desbloqueio no primeiro gesto; fallback silencioso sem erros de console.

## 4. Checklist Forense Binário
- [ ] Origem acústica real verificada (`0.001 <= SFM <= 0.85`).
- [ ] Zero `OscillatorNode`, `createOscillator`, `PeriodicWave` ou `Math.sin(` em buffers.
- [ ] LUFS `-16.0` (UI) / `-14.0` (crítico) com True Peak dentro do limite.
- [ ] Envelope sub-5ms + DC blocker 20Hz + HRTF + `AudioBuffer` pré-decodificado.
- [ ] Mute global funcional e zero erros/404 em `browser_console_logs`.
