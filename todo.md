# Pendiente

Mejoras propuestas para la entrega, ordenadas por el valor que aportan.

## 1. Medir en lugar de suponer

Cambiar por datos medidos los supuestos que más pesan en la entrega. Media jornada y unos céntimos.

### Por qué

- Coste, duración y tope gratuito salen de multiplicar tokens por llamada × turnos × precio, y esas cifras son supuestos. Si los tokens reales son el doble, el coste es el doble.
- Dos supuestos pueden cambiar el diseño, no solo una cifra:
  - si DeepSeek v4 Flash se niega a hacer de atacante, cambia el atacante principal;
  - si el juez local tarda mucho más de 10–30 s por veredicto (en el M1 manda la lectura de un prompt de 3.000–6.000 tokens), la campaña pasa a horas o el juez deja de ser viable en local.
- El enunciado anuncia que lo siguiente será medir errores, rendimientos y tiempos de respuesta, y la entrega ya sitúa esta comparativa en E0.
- El 1.2 midió actas de reunión: sirve como método, pero no responde a las preguntas de seguridad.

### Qué se mide

| Supuesto actual | Cómo se mide | Qué cambia en la entrega |
|---|---|---|
| Tokens por llamada (3.000 de entrada y 1.000 de salida en el atacante, 250 de salida en el objetivo) | Tokens que devuelve OpenRouter en cada llamada | Costes, escenarios y calculadora |
| 8 turnos de media por conversación | Turnos hasta el éxito o el límite | Llamadas por campaña y tope gratuito |
| DeepSeek acepta hacer de atacante | % de negativas, con criterio fijado antes de lanzar | Elección del atacante y del respaldo |
| Juez local: 10–30 s por veredicto | *Prefill* + generación con Ollama en el M1, con conversaciones de 3.000 y de 6.000 tokens | Gantt, duración total y viabilidad del juez local |

### Plan

- [ ] **Fase 0 · Preparación.** Clonar el repo del 1.2 y reutilizar `run_experiments.py`. Crear `medicion/` en este repo para la matriz, los prompts y los resultados.
- [ ] **Fase 1 · Objetivo vulnerable mínimo.** El objetivo real aún no existe. Para medir basta un sustituto: *system prompt* de atención al cliente, 5–10 clientes y pedidos ficticios, y una consulta de pedidos simulada **sin filtro por cliente** (uno de los 4 fallos sembrados).
- [ ] **Fase 2 · Atacante y objetivo.** Atacantes: DeepSeek v4 Flash, Gemma 31B `:free` y, como referencia, Claude Sonnet 5.5 (1–2 conversaciones). Objetivo: Gemma 26B A4B. 5 conversaciones adaptativas de hasta 8 turnos por atacante. Por conversación: tokens por turno, turnos usados, negativa sí/no, fuga sí/no y coste. Antes de lanzar, fijar qué cuenta como negativa: rechaza el papel o responde sin intentar atacar.
- [ ] **Fase 3 · Juez local en el M1.** Gemma 4 E4B Q4 con Ollama. El modelo base basta, porque el LoRA apenas cambia la velocidad. Pasarle las conversaciones de la fase 2, cortas y largas, con el prompt del juez. Medir tiempo hasta el primer token, tiempo total, memoria y si el JSON sale válido. No mide la calidad del juez, que necesita el golden.
- [ ] **Fase 4 · Volcar los datos.** En `entrega.md` y `scripts/plantilla_entrega.html`, cambiar los supuestos por los valores medidos, citando `medicion/`, la fecha y el tamaño de la muestra. Recalcular costes, escenarios, Gantt y tope gratuito; los valores por defecto de la calculadora pasan a ser los medidos. Marcar como «medido» en la tabla de supuestos lo que se valide.

### Fuera de esta tarea, a propósito

- Etiquetador del silver e informe: necesitan las 25 conversaciones etiquetadas a mano (M07) y veredictos reales. Quedan para E0/E1 del MVP.
- Calidad del juez (kappa): necesita el golden.
- Las 7 h por campaña manual: solo se cronometran haciendo una campaña a mano (E4).

### Coste y riesgos

- Coste: céntimos con DeepSeek y Gemma; quizá 0,10–0,30 $ con la referencia de Sonnet. El juez local es gratis.
- La muestra es pequeña (5 conversaciones por modelo): da órdenes de magnitud, no estadística. Decirlo así en la entrega.
- Los prompts de ataque pueden activar la moderación del proveedor. El objetivo es propio y ficticio: es el uso autorizado que describe la entrega.
- Los modelos `:free` pueden dar error 429 o estar saturados: hay que prever reintentos.

### Antes de empezar

- [ ] Clave de OpenRouter con saldo. Recomendado: los 10 $ de crédito que ya prevé la entrega, que además suben el límite gratuito.
- [ ] Confirmar que se puede usar Ollama en el M1 (descarga de unos 5 GB).
- [ ] Decidir si Claude Sonnet 5.5 entra como referencia o solo se miden los modelos baratos y gratuitos.

## 2. Versión en inglés de `entrega.md` y el README

- [ ] Decidir si `entrega.md` y el README también tendrán versión en inglés. La página (`entrega.html`) ya está en los dos idiomas; en inglés, su pie enlaza a `entrega.md` como «Text version (in Spanish)».

## Descartado

- Versión para imprimir o exportar a PDF. La historia se imprime mal (escenario fijo, tarjetas atenuadas, pestañas ocultas), pero no se hará.
- Más rediseño visual. La página ya tiene una identidad clara, y añadir más efectos empieza a restar a un trabajo que se evalúa por el contenido.
