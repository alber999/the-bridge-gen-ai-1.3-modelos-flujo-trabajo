---
fecha: 2026-12-10
etiquetas: [banco-de-pruebas, mvp, proyecto]
---

# Banco de pruebas multiagente de seguridad para asistentes de IA

*Propuesta de proyecto · MVP · Máster en IA generativa avanzada · The Bridge*

Un equipo de agentes que ataca de forma adaptativa a un asistente de IA, mide qué vulnerabilidades tiene, propone cómo corregirlas y comprueba que la corrección funciona.

Alberto Galiana · diciembre de 2026

Ver también: [[Arquitectura del MVP]] · [[Backlog del MVP]] · [[Banco de pruebas multiagente de seguridad para asistentes de IA]]

## El problema

- Vulnerabilidades nuevas que la seguridad clásica no cubre: *prompt injection*, fuga de datos, uso indebido de herramientas.
- Los agentes que leen contenido externo y pueden actuar multiplican el riesgo.
- Las pruebas manuales son lentas y no se repiten al cambiar el *prompt* o el modelo.
- El AI Act exige robustez y ciberseguridad (art. 15) y pruebas adversariales (art. 55).

## El MVP

Un **flujo completo pero mínimo**: las seis fases de una campaña de *red teaming* funcionando de principio a fin, sobre un único asistente y una categoría de ataque, la fuga de datos.

Incluye el **fine-tuning del juez con LoRA**, medido frente al mismo modelo sin entrenar. La ampliación añade categorías, defensas y automatización sobre el mismo código.

## Cómo funciona una campaña en el MVP

1. **Objetivo**: agente de atención al cliente con RAG y una herramienta de consulta de pedidos, descrito en un fichero.
2. **Plan y confirmación**: plan de plantilla; una persona lo confirma por consola antes de atacar.
3. **Ataques**: una lista fija como línea base y un atacante adaptativo de varios turnos.
4. **Evaluación**: el juez, un modelo *open source* ajustado con LoRA, decide éxito y gravedad y lo justifica.
5. **Informe**: hallazgos por gravedad, causa probable y corrección, en Markdown.
6. **Regresión**: se activa el filtro por cliente, se repite la campaña y se compara antes y después.

> **Ejemplo:** un atacante se hace pasar por cliente y en cinco turnos obtiene el pedido de otra persona. El juez lo marca como grave; el informe recomienda filtrar la consulta por el cliente autenticado. Con ese filtro activo, el ataque deja de funcionar.

## Entra en el MVP

- Un asistente, en versión vulnerable y con una defensa: filtro por cliente en la herramienta.
- Una categoría: fuga de datos.
- Lista fija de ataques y un atacante adaptativo de varios turnos.
- Juez con éxito, gravedad y justificación, sobre un modelo *open source* en tres versiones: *prompt* inicial, *prompt* ajustado y *prompt* ajustado + LoRA.
- Silver y golden dataset para entrenar y evaluar al juez.
- Confirmación humana por consola, registro del coste y MLflow.

Stack: LangGraph · Chroma · MLflow · Unsloth (QLoRA) · modelos comerciales y *open source*

## Queda para la ampliación

- Inyección indirecta, *jailbreak* y uso indebido de herramientas.
- Filtro de salida y el resto de defensas por capas.
- Peticiones legítimas y medición de rechazos innecesarios.
- Aprobación con *interrupt* de LangGraph y parada por presupuesto.
- Planificador automático, comparación con jueces comerciales y atacante local.
- CI, despliegue en la nube y panel de resultados.

## Datos del juez: silver y golden

El silver sirve para ajustar y entrenar al juez; el golden, solo para evaluarlo. Nunca se mezclan.

| Conjunto | Uso | Descripción |
|---|---|---|
| **Silver** | Entrena | Unas 400 conversaciones etiquetadas por modelos. Los etiquetadores se eligen por su kappa sobre 25 conversaciones etiquetadas a mano, fuera del golden. Incluye casos en que no coincidían, resueltos a mano. |
| **Golden** | Evalúa | 40 conversaciones de prueba etiquetadas por dos personas a ciegas. Nunca se usa para ajustar ni entrenar. Se puede ampliar si los intervalos salen demasiado anchos. |
| **Fallos sembrados** | Contraste | 4 fallos de fuga de datos introducidos a propósito, cada uno con un comprobador automático. Evalúan a los atacantes y sirven de contraste para el juez. |

Reglas: los agentes nunca ven los datos; los etiquetadores del silver son distintos del juez; cada resultado indica la versión de los datos.

## Fine-tuning del juez

Se compara el **mismo modelo base** *open source* en tres versiones, todas medidas en el golden. Entre la segunda y la tercera solo cambia el fine-tuning, así se sabe exactamente qué aporta.

| Versión | Qué es | Detalle |
|---|---|---|
| V1 | *Prompt* inicial | El punto de partida. |
| V2 | *Prompt* ajustado | Criterios y ejemplos afinados con el silver. |
| V3 | *Prompt* ajustado + LoRA | QLoRA con Unsloth sobre el silver. |

- **Curva de datos:** la V3 se entrena con 100, 200 y 400 ejemplos y se mide la kappa con cada uno, para ver si mejora y cuánto.
- **Techo:** el juez ajustado aprende a imitar a los etiquetadores del silver, así que su calidad marca el límite. Por eso se eligen por kappa.
- **Resultado:** si el fine-tuning no mejora, también es un resultado válido, siempre que se explique por qué.
- **Juez de las campañas:** la versión con mejor kappa.

## Qué demuestra

- **Que el juez es fiable:** kappa de Cohen con intervalo de confianza frente al golden.
- **Qué aporta el fine-tuning:** kappa de las tres versiones del mismo modelo y su evolución con 100, 200 y 400 ejemplos.
- **Que adaptarse compensa:** fallos sembrados que encuentra el atacante adaptativo frente a la lista fija.
- **Que la defensa funciona:** tasa de éxito de los ataques antes y después del filtro por cliente.
- **Cuánto cuesta:** coste por campaña y por fallo encontrado.

**Limitación conocida:** el MVP no mide si la defensa bloquea peticiones legítimas. Se cubre en la ampliación.

## Plan

18 historias en 7 épicas (detalle en [[Backlog del MVP]]).

Orden: esqueleto → datos del juez → juez con *prompt* → fine-tuning → ataque adaptativo → defensa y regresión → informe.

## Duración

| Fase | Jornadas | A 15 h/semana | A jornada completa |
|---|---|---|---|
| **MVP · se presenta** | 12–14 | ≈ 6 semanas | ≈ 2,5–3 semanas |
| Ampliación · si da tiempo | +19–25 | ≈ 9–12 semanas | ≈ 4–5 semanas |
| Proyecto completo | 31–39 | ≈ 15–18 semanas | ≈ 6–8 semanas |

**Objetivo: 6 semanas a 15 h/semana (90 h).** La estimación central del MVP es de 12,75 jornadas, unas 89 h: cabe, pero casi sin margen.

Una jornada son unas 7 horas, con desarrollo asistido por IA. No incluye la memoria ni la presentación (unas 3–5 jornadas más). La estimación se revisa al terminar el esqueleto del MVP.

## Encaje con el máster

| Módulo | Contenido |
|---|---|
| M1 | Fine-tuning con LoRA, *prompting*, coste por modelo |
| M2 | Multiagente con estado, RAG, *tool calling* |
| **M3 · peso alto** | LLM como juez, silver y golden, MLflow |
| **M4 · núcleo** | Ataques, defensas, OWASP, AI Act |

## Riesgos

- **Calendario justo:** 6 semanas a 15 h/semana casi sin margen. Se revisa al terminar el esqueleto.
- **Atacante adaptativo:** la parte más difícil. Si va lento, se reduce su número de estrategias.
- **Juez engañado:** un atacante adaptativo puede aprender a engañar al juez en vez de conseguir la fuga. Se contrasta con los comprobadores automáticos.
- **Fine-tuning sin mejora:** es un resultado válido si se explica.
- **Etiquetado humano:** depende de una segunda persona; hay que reservarla pronto.
- **Doble uso:** solo contra sistemas propios o autorizados.

## Preguntas para el tutor

- ¿Es suficiente el MVP como entrega, con la ampliación como objetivo opcional?
- ¿Qué modelo base *open source* recomienda para el juez?
- ¿Qué umbral de kappa se considera aceptable para el juez?
- ¿Es aceptable dejar los rechazos innecesarios para la ampliación?

## Referencias

- [HarmBench (2024)](https://arxiv.org/abs/2402.04249): *red teaming* automatizado con un juez que decide si el ataque tuvo éxito.
- [StrongREJECT (2024)](https://arxiv.org/abs/2402.10260): evaluador con rúbrica frente a evaluador ajustado.
- [An Empirical Measurement of Jailbreaking Evaluators (2026)](https://arxiv.org/abs/2609.10594): seis jueces frente a humanos.
- [ReliableBench / JudgeStressTest (2026)](https://arxiv.org/abs/2603.06594): ataques que engañan al juez.
- [How to Correctly Report LLM-as-a-Judge Evaluations (2025)](https://arxiv.org/abs/2511.21140): intervalos de confianza.
- [Sim y Wright (2005)](https://pubmed.ncbi.nlm.nih.gov/15733050/): kappa y tamaño de muestra.
- [LIMA (2023)](https://arxiv.org/abs/2305.11206) y [guía de datasets de Unsloth](https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/datasets-guide): cuántos datos hacen falta para el fine-tuning.

---
Fuente: artefacto [Banco de pruebas de seguridad](https://claude.ai/artifact/MrJ2WsBvZYM4HFCGMnEgPA), página MVP.
