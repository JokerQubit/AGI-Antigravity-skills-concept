---
name: modern_ui_craft
version: 6.0.0
description: "Use when building, styling, or refining UI components, web pages, layouts, animations, micro-interactions, dashboards, or generating product visuals. Enforces 120Hz/ProMotion 2nd-order spring physics (sub-critical damping 0.72-0.86, k/m < 57600) via framer-motion, GPU compositor isolation (transform/opacity), 8-variable optical photography prompts for the image-generator subagent, machined 1:1 control micro-renders instead of generic SVGs/Unicode glyphs, real poster-backed video, and CLS=0.000 / INP<=16ms runtime targets."
---

# Modern UI Craft & Perceptual Engineering — Hyper-Cortex v6.0

Playbook de engenharia perceptual e design de interfaces em padrão de excelência. Os snippets `framer-motion`, CSS de grão analógico e prompts de micro-renders residem em [`references/components-and-prompts.md`](references/components-and-prompts.md) (leia sob demanda).

> **Escopo & Roteamento v6.0:** Aplicável a qualquer alteração visual, componente interativo, layout ou animação. Para validação real no Chrome via `browser-mcp`, acione `browser_visual_reasoning`; para feedback sonoro, acione `tactile_audio_sfx`.
> - **Implementação Paralela de Componentes & Motion:** **Helium Medium** (`gemini-helium-medium`, padrão) ou **Helium XHigh** (`gemini-helium-xhigh`, último caso)
> - **Arquitetura Visual Complexa & Auditoria Perceptual Final:** **Gemini 4 Neon Medium** (`gemini-4-neon-medium`)

## 1. Cinemática 120Hz (Física de Molas de 2ª Ordem)
- Proibido `transition: all 300ms ease-in-out` em componentes dinâmicos/interativos.
- Operar em regime sub-crítico calibrado ($\zeta \in [0.72, 0.86]$) com estabilidade numérica a 120Hz ($k/m < 57600$; com $m=1$, $k \le 2000$).
- Animar estritamente `transform` e `opacity` (`will-change: transform`); evitar `width`, `height`, `top`, `margin`, `padding`.

## 2. Direção Fotográfica (`image-generator`, 8 Variáveis)
- Proibido clichês neon/hologramas/isométricos flutuantes/texto ilegível.
- Todo prompt para o subagente `image-generator` combina: **$V_1$** sujeito físico/material + **$V_2$** câmera/sensor + **$V_3$** lente prime & DoF + **$V_4$** iluminação 3-pontos + **$V_5$** micro-aberrações ópticas + **$V_6$** ciência de cor/LUT + **$V_7$** acabamento superficial tátil + **$V_8$** negativo rigoroso anti-clichê.
- Controles táteis de destaque: micro-renders 1:1 dedicados ou tipografia suíça (zero emojis ou glifos Unicode `▶`, `❚❚`, `→`).

## 3. Vídeo Real & Telemetria
- `<video>` sempre com `poster` local estático (zero vídeo sintético por pan/zoom em canvas).
- Metas obrigatórias via `browser_visual_reasoning` (`perceptual_audit.js`): `CLS = 0.000`, `INP <= 16ms`, `droppedFrames === 0` em repouso, `0` erros/warnings/404 no console.

## 4. Checklist Forense Binário
- [ ] **Molas 120Hz:** `framer-motion` com `motionTokens` ($\zeta \in [0.72, 0.86]$, $k/m < 57600$); zero `transition: all 300ms ease-in-out`.
- [ ] **Isolamento de GPU:** apenas `transform`/`opacity` com `will-change: transform`.
- [ ] **CLS = 0.000 & INP <= 16ms:** verificados via `perceptual_audit.js`.
- [ ] **Fotografia 8 Variáveis:** zero clichês neon/isométricos.
- [ ] **Controles Dedicados:** micro-renders 1:1 ou tipografia suíça; zero glifos Unicode/emojis.
- [ ] **Gestos & Console Limpo:** manipulação direta fluida; zero erros/404 em `browser_console_logs`.
