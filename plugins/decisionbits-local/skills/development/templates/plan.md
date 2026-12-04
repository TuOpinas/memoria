---
estado: borrador
actualizado: AAAA-MM-DD
aportacion: "[What this plan adds, in one sentence]"
basado_en: [area/proyecto/entregables/diseno.md]
---

# Plan

Generated from the design: the phases say what value each one delivers, and the pieces what each one builds. Nothing else lives here: a piece's state comes from the follow-up, from GitHub, and its scenarios live in the repository beside their tests (`RESUMEN.md` of the acceptance tests folder), approved in the piece's pull request. Changing a phase or the scope takes a decision; adding, splitting or detailing pieces of the phase in progress does not.

## Fases
| Fase | Qué podrá hacer quién | Versión | Listo cuando | Estado |
|---|---|---|---|---|
| F1 · [name] | [One sentence] | [version] | [Something that is checked] | en curso |
| F2 · [name] | | | | pendiente |

Estado: `cerrada`, `en curso` (only one) or `pendiente`.

### F1 en llano
[One sentence: what this phase improves for whoever uses the product, without jargon.]

| Pieza | Qué arregla |
|---|---|
| P01 | [In plain words, what changes for the person] |

Horas: waits on [person]: [what]. Claude: [time] · [tokens], as the tool reports them, blank where it gives none.

Uso real: [what whoever accepts noted in the pull request, using what the phase delivered for real tasks, that the scenarios missed.]

Al cerrar la fase, cada línea del alcance:

| Línea del alcance | Queda |
|---|---|
| [1. One sentence] | [entregada · planeada para F2 · retirada por #decisión] |

One block like this per phase, written when it is planned; «Uso real» and the scope's lines are filled at the phase gate.

## Piezas
Those of closed phases stay, and an identifier is never reused. «Horas» is optional: hours of session with AI, left empty if not estimated. A piece without acceptance tests says so in «Qué entrega» («technical piece, without scenarios»).

| Pieza | Fase | Qué entrega | Horas |
|---|---|---|---|
| P01 · [name] | F1 | [One sentence] | [1.5] |
