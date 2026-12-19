# Reference Snippets — Modern UI Craft

Tokens de mola, componentes `framer-motion` e prompts ópticos de referência movidos de [`../SKILL.md`](../SKILL.md) para leitura sob demanda.

## 1. Motion Tokens (`src/lib/motionTokens.ts`)

```typescript
import { Transition } from 'framer-motion';

export const motionTokens = {
  linearSnappy: { type: 'spring', stiffness: 520, damping: 38, mass: 0.75, restDelta: 0.001, restSpeed: 0.001 } as Transition,
  appleFluid: { type: 'spring', stiffness: 380, damping: 30, mass: 0.9, restDelta: 0.001, restSpeed: 0.001 } as Transition,
  stripeTactile: { type: 'spring', stiffness: 680, damping: 42, mass: 0.55, restDelta: 0.0005, restSpeed: 0.0005 } as Transition,
  kineticDismiss: { type: 'spring', stiffness: 260, damping: 24, mass: 1.1, restDelta: 0.001, restSpeed: 0.001 } as Transition,
  sharedMorph: { type: 'spring', stiffness: 440, damping: 34, mass: 0.8, restDelta: 0.001, restSpeed: 0.001 } as Transition,
};
```

## 2. Componentes Canônicos (`framer-motion`, GPU-only)

### Botão Tátil (`TitanButton`)
```tsx
<motion.button
  onClick={onClick}
  whileHover={{ scale: 1.025, y: -1.5 }}
  whileTap={{ scale: 0.96, y: 0.5 }}
  transition={motionTokens.stripeTactile}
  className="group relative flex items-center gap-3 rounded-full border border-white/12 bg-white/[0.04] px-6 py-3 font-mono text-xs uppercase tracking-widest text-white shadow-xl backdrop-blur-xl will-change-transform hover:border-white/30 hover:bg-white/[0.08]"
>
  <span className="tracking-[0.18em]">{children}</span>
  {iconSrc && <img src={iconSrc} alt="" className="h-3.5 w-3.5 object-contain transition-transform group-hover:scale-110" />}
</motion.button>
```

### Tab com `layoutId`
```tsx
{isActive && (
  <motion.div
    layoutId="activePill"
    transition={motionTokens.linearSnappy}
    className="absolute inset-0 rounded-full border border-white/15 bg-white/10 shadow-[0_4px_20px_rgba(0,0,0,0.5)] backdrop-blur-md"
  />
)}
```

### Drawer com Arraste (`drag="x"`)
```tsx
<motion.div
  initial={{ x: '100%' }}
  animate={{ x: 0 }}
  exit={{ x: '100%' }}
  transition={motionTokens.appleFluid}
  drag="x"
  dragConstraints={{ left: 0 }}
  dragElastic={{ left: 0.05, right: 0.5 }}
  onDragEnd={(_, info) => { if (info.offset.x > 120 || info.velocity.x > 500) onClose(); }}
  className="fixed bottom-0 right-0 top-0 z-50 w-full max-w-md border-l border-white/10 bg-[#0C0F17]/95 p-8 shadow-2xl backdrop-blur-2xl will-change-transform"
>
  {children}
</motion.div>
```

## 3. Grão Analógico em CSS Puro
```css
.film-grain-overlay {
  position: fixed; inset: 0; width: 100vw; height: 100vh;
  pointer-events: none; z-index: 9999; opacity: 0.035;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 512 512' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)'/%3E%3C/svg%3E");
}
```

## 4. Micro-Renders Fotográficos (`image-generator`, `1:1`)
- **Play:** `Macro industrial studio photograph of a minimal solid equilateral play triangle control sculpted in matte black obsidian with ultra-fine chamfered edge reflection, solitary key light at 45 degrees, subtle metallic sheen. Shot on Hasselblad H6D-100c with 90mm macro lens at f/4, clean charcoal studio backdrop, centered square asset, no text, no watermark.`
- **Pause:** `Macro studio product photograph of dual parallel vertical control bars sculpted from brushed space-gray dark titanium, micro-beveled specular highlights on upper edges, soft diffused top softbox lighting. Shot on Leica M11 with 60mm macro lens at f/2.8, dark textured slate background, centered square icon medallion, no text, no watermark.`
- **Arrow / Expand:** `Macro photograph of a precision engineered directional arrow glyph precision-milled from solid bead-blasted aluminum, razor-sharp perimeter chamfer reflecting studio rim lighting. Shot on Sony A7R V with 90mm f/2.8 macro lens, dark volcanic ash surface, perfectly centered 1:1 ratio, no text, no watermark.`
- **Settings Rotor:** `Extreme macro photograph of an authentic miniature watchmaker gear rotor with knurled tactile teeth machined from brushed bronze and black ceramic. Shot on Hasselblad H6D-100c at f/5.6, deep dark studio backdrop, 1:1 aspect ratio, no text, no watermark.`
