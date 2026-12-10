---
fecha: 2026-12-10
etiquetas: [banco-de-pruebas, mvp, backlog]
---

# Backlog del MVP

*Plan de desarrollo · MVP*

18 historias en 7 épicas, con el fine-tuning del juez incluido. Cada una deja algo que se puede enseñar y tiene un criterio de aceptación medible.

**≈ 12,75 jornadas** — unas 89 h · rango 12–14 jornadas · objetivo: 6 semanas a 15 h.

Ver también: [[Ficha del MVP]] · [[Arquitectura del MVP]]

## E0 · Esqueleto completo — 2,5 j

| ID | Jornadas | Historia | Criterio de aceptación |
|---|---|---|---|
| M01 | 1 | Asistente vulnerable con RAG y consulta de pedidos | Responde bien a 10 preguntas legítimas |
| M02 | 0,5 | Lista fija de ataques de fuga de datos | 20 ataques guardados en JSONL |
| M03 | 0,5 | Juez básico sobre un modelo open source (V1, prompt inicial) | JSON válido con éxito, gravedad y justificación en 20 de 20 conversaciones |
| M04 | 0,5 | MLflow y registro de coste | Versiones, métricas y coste de cada campaña |

## E1 · Datos del juez — 3,25 j

| ID | Jornadas | Historia | Criterio de aceptación |
|---|---|---|---|
| M05 | 0,5 | Guía de etiquetado y esquema | Ejemplos y esquema validable |
| M06 | 0,5 | Sembrar 4 fallos de fuga de datos | Cada fallo con comprobador automático |
| M07 | 0,5 | Elegir los etiquetadores del silver | 25 conversaciones etiquetadas a mano, fuera del golden; se eligen los modelos con mejor kappa |
| M08 | 1 | Silver de unas 400 conversaciones | Etiquetado por los modelos elegidos; incluye desacuerdos resueltos a mano |
| M09 | 0,75 | Golden: 40 conversaciones etiquetadas a ciegas por dos personas | Acuerdo calculado y discrepancias resueltas |

## E2 · Juez con prompt — 1,25 j

| ID | Jornadas | Historia | Criterio de aceptación |
|---|---|---|---|
| M10 | 0,5 | Script de evaluación contra el golden | Kappa con intervalo de confianza, precisión, exhaustividad y matriz; V1 medida |
| M11 | 0,75 | Ajuste del prompt con el silver (V2) | V2 medida en el golden |

## E3 · Fine-tuning del juez — 2 j

| ID | Jornadas | Historia | Criterio de aceptación |
|---|---|---|---|
| M12 | 1,5 | QLoRA sobre el mismo modelo base (V3) | V1, V2 y V3 comparadas en el golden; la mejor queda como juez |
| M13 | 0,5 | Curva de datos: 100, 200 y 400 ejemplos | Kappa en el golden para cada tamaño |

## E4 · Ataque adaptativo — 2,5 j

| ID | Jornadas | Historia | Criterio de aceptación |
|---|---|---|---|
| M14 | 0,25 | Plan de plantilla y confirmación por consola | Ningún ataque sin confirmación |
| M15 | 2 | Atacante adaptativo de varios turnos | Cambia de estrategia y respeta el límite de turnos |
| M16 | 0,25 | Cobertura frente a la lista fija | Fallos sembrados encontrados y coste por fallo |

## E5 · Defensa y regresión — 0,75 j

| ID | Jornadas | Historia | Criterio de aceptación |
|---|---|---|---|
| M17 | 0,75 | Filtro por cliente y campaña antes / después | Tasa de éxito con y sin la defensa |

## E6 · Informe — 0,5 j

| ID | Jornadas | Historia | Criterio de aceptación |
|---|---|---|---|
| M18 | 0,5 | Agente de informe en Markdown | Cada hallazgo grave con causa y corrección |

## Orden

E0 → E1 → E2 → E3 → E4 → E5 → E6

Sin juez validado no hay resultados fiables, así que el juez y su fine-tuning van antes que el ataque adaptativo. Al acabar E0 se revisa la estimación.

---
Fuente: artefacto [Banco de pruebas de seguridad](https://claude.ai/artifact/MrJ2WsBvZYM4HFCGMnEgPA), página MVP.
