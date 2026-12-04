---
estado: borrador
actualizado: AAAA-MM-DD
aportacion: "[What this design adds, in one sentence]"
basado_en: []
---

# Diseño

The base of a development project: Claude drafts it with whoever accepts, from what they want and from the prototypes, and whoever accepts approves it. The architecture (`arquitectura.md`) and the plan (`plan.md`) are generated from it; neither adds what this document does not say.

**The rule:** what is not here (a screen, a rule, a concept) enters only with a decision, and that session brings this document up to date first; the architecture is then generated again.

## Objetivo
[What the product solves and for whom, in two lines.]

## Alcance
[What it is for, in a few points. What does not serve one of them is outside the scope, and the scope changes first, by a decision that says it extends it.]
1. [One sentence]

No entra: [what it will not do, and where it lives if it lives elsewhere.]

## Cómo funciona
1. [The first thing that happens, in one sentence of whoever uses it]
2. [The next]

## Reglas
The business rules the product has to keep.

| Regla | Excepción |
|---|---|
| [One sentence] | [When it does not apply] |

What applies of these, one line each, with its rule or «no aplica»:
- Seguridad: [the rule, or «no aplica»]
- Datos personales: [which, where they live and who sees them, or «no aplica»]
- Carga esperada: [how many people or calls, and when, or «no aplica»]
- Accesibilidad: [what is met, or «no aplica»]
- Costo de operación: [what it costs a month to run, and the ceiling, or «no aplica»]
- Un fallo en Prod: [how it is noticed and how it is undone]

## Lo que está abierto
- [What is not decided yet, and who decides it]

## Prototipos
- [Link or path from the root, and what it shows · date]
