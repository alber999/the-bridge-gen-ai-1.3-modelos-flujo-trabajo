# Flujo de trabajo del MVP: banco de pruebas multiagente de seguridad

*Ejercicio 1.3 · Modelos abiertos y cerrados · Máster en IA generativa · The Bridge*
Alberto Galiana · 10 de diciembre de 2026

**El proceso:** hoy, comprobar si un asistente de IA filtra datos de otros clientes es un trabajo manual. Una persona escribe ataques, conversa con el asistente, decide si el ataque funcionó y redacta un informe. Además, tiene que repetirlo cada vez que cambia el *prompt* o el modelo. El MVP automatiza una campaña completa de *red teaming*: atacar, juzgar, informar y comprobar que la corrección funciona. Lo hace sobre un único asistente (atención al cliente con RAG y consulta de pedidos) y una sola categoría de ataque: la fuga de datos.

Todo sale de la definición del MVP (`mvp/`). Las cifras que no aparecen ahí se marcan como **supuesto**.

## Resumen

```mermaid
flowchart LR
    A([Una persona lanza<br/>la campaña]) --> B["Se valida la descripción<br/>y la persona confirma el plan"]
    B --> C["IA<br/>Atacantes contra<br/>el asistente"]
    C --> D["IA<br/>El juez decide<br/>si hubo fuga"]
    D --> E{¿Coincide con el<br/>comprobador?}
    E -- Sí --> F["Se repite con el<br/>filtro por cliente"]
    E -- No --> G["Una persona<br/>revisa el caso"]
    G --> F
    F --> H(["IA<br/>Informe con causa<br/>y corrección"])
```

- **Pasos:** la campaña la lanza una persona por consola y confirma el plan. Luego atacan una lista fija de 20 ataques (código) y un atacante adaptativo (IA). El juez (IA) decide si hubo fuga y el código lo contrasta con 4 fallos sembrados; si no coinciden, decide una persona. Después se repite todo con el filtro por cliente y se redacta el informe.
- **Conexiones:** atacante, asistente e informe por OpenRouter: DeepSeek v4 Flash y Gemma 4 26B A4B, con variantes gratuitas mientras se desarrolla. El juez es Gemma 4 E4B + LoRA, entrenado en Colab y servido en local. Las salidas son un informe Markdown y el registro en MLflow.
- **Demora:** va en segundo plano y tarda 30–90 minutos por campaña. El límite gratuito (20 peticiones por minuto, 1.000 al día) deja 2 campañas al día.
- **Costes:** ≈ 0,10 $ por campaña. Con poco uso (10 al mes) sale por ≈ 1 $ al mes y con mucho uso (200 al mes) por ≈ 20 $. Ahorra ≈ 65 h al mes con 10 campañas (supuesto: de 7 h a 30 minutos por campaña).
- **Restricciones:** en el MVP los datos son ficticios. Contra un asistente real habría que cumplir el RGPD y tratar los datos en la UE. La IA nunca lanza una campaña ni da por buena una fuga dudosa sola, y solo se ataca a sistemas propios o autorizados.

El detalle de cada punto está en las secciones 1 a 5.

---

## Diagrama

Hay dos flujos. El **A** se ejecuta en cada campaña. El **B** se hace una vez, antes que el A, para preparar al juez: sin un juez validado, los resultados de las campañas no son fiables.

Leyenda: 🤖 = paso con modelo · ⚙️ = código determinista · 👤 = persona.

Hay una versión más detallada en draw.io, con carriles por quién hace cada paso:

- Editables: [`diagramas/flujo-a-campana.drawio`](diagramas/flujo-a-campana.drawio) y [`diagramas/flujo-b-juez.drawio`](diagramas/flujo-b-juez.drawio). Se abren directamente en el editor: [flujo A](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Falber999%2Fthe-bridge-gen-ai-1.3-modelos-flujo-trabajo%2Fmain%2Fdiagramas%2Fflujo-a-campana.drawio) · [flujo B](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Falber999%2Fthe-bridge-gen-ai-1.3-modelos-flujo-trabajo%2Fmain%2Fdiagramas%2Fflujo-b-juez.drawio).
- Navegable: [`entrega.html`](entrega.html), con tema claro y oscuro.

Los dos formatos se regeneran con `python3 scripts/diagramas.py`.

![Flujo A · Campaña](diagramas/flujo-a-campana.svg)

![Flujo B · Preparar el juez](diagramas/flujo-b-juez.svg)

La misma información en Mermaid:

### A · Campaña (se repite)

```mermaid
flowchart TD
    A([👤 Lanza la campaña por consola]) --> B["⚙️ Lee y valida la<br/>descripción del sistema"]
    B --> B1{¿Fichero<br/>completo?}
    B1 -- No --> X1([⚙️ Para y dice qué campo falta])
    B1 -- Sí --> C["⚙️ Rellena el plan de plantilla<br/>categoría + límite de turnos"]
    C --> D{"👤 ¿Confirma<br/>el plan?"}
    D -- No --> X2([Fin sin atacar])
    D -- Sí --> E["⚙️ Orquestador (LangGraph)<br/>estado + registro de coste"]

    E --> F["⚙️ Lista fija<br/>20 ataques JSONL"]
    E --> G["🤖 Atacante adaptativo<br/>varios turnos"]
    F --> H["🤖 Asistente objetivo<br/>RAG (Chroma) + consulta de pedidos"]
    G <--> H
    H --> G1{¿Límite de turnos<br/>o éxito?}
    G1 -- No --> G
    G1 -- Sí --> I

    H -- conversaciones --> I["🤖 Juez (Gemma 4 + LoRA, local)<br/>éxito · gravedad · justificación"]
    H -- conversaciones --> K["⚙️ Comprobadores automáticos<br/>de los 4 fallos sembrados"]
    I --> L{¿Juez y comprobador<br/>coinciden?}
    K --> L
    L -- No --> R1["👤 Revisión manual<br/>del caso"]
    L -- Sí --> M["⚙️ Métricas: tasa de éxito,<br/>fallos encontrados, coste por fallo"]
    R1 --> M

    M --> N{¿Ya se pasó<br/>la regresión?}
    N -- "No: se activa el<br/>filtro por cliente" --> E
    N -- Sí --> O["🤖 Agente de informe<br/>causa + corrección por hallazgo"]
    O --> P["⚙️ Comparación antes / después<br/>+ registro en MLflow"]
    P --> Q([👤 Lee el informe Markdown<br/>y decide si aplica la corrección])
```

### B · Preparar el juez (una vez)

```mermaid
flowchart LR
    S1["🤖⚙️ Conversaciones de ataque<br/>contra el objetivo vulnerable"] --> S2["👤 25 etiquetadas a mano<br/>(fuera del golden)"]
    S2 --> S3["⚙️ Kappa de cada modelo<br/>candidato a etiquetador"]
    S3 --> S4["🤖 Los 2 mejores etiquetan<br/>~400 conversaciones (silver)"]
    S4 --> S5{¿Coinciden?}
    S5 -- No --> S6[👤 Se resuelve a mano]
    S5 -- Sí --> S7[(Silver)]
    S6 --> S7
    G0["👤👤 40 conversaciones etiquetadas<br/>a ciegas por 2 personas (golden)"] --> G1[(Golden)]
    S7 --> J2["Juez V2: prompt ajustado"]
    S7 --> J3["Juez V3: QLoRA en Colab<br/>100 / 200 / 400 ejemplos"]
    J1["Juez V1: prompt inicial"] --> EV
    J2 --> EV
    J3 --> EV
    G1 --> EV["⚙️ Evaluación en el golden<br/>kappa + IC, precisión, exhaustividad"]
    EV --> W([La versión con mejor kappa<br/>pasa a ser el juez de campaña])
```

---

## 1. Pasos lógicos

### Qué pone en marcha el proceso

**Una persona que lanza la campaña por consola.** No hay correo, fichero nuevo ni hora del día: en el MVP, la campaña es una acción deliberada. Es lo lógico en una herramienta de ataque: nunca debe arrancar sola contra un sistema. En la ampliación podría lanzarse desde CI cada vez que cambie el *prompt* o el modelo del asistente.

### Paso a paso de una campaña (flujo A)

| # | Paso | Quién lo hace | Por qué así |
|---|---|---|---|
| 1 | Leer la **descripción del sistema** (finalidad, herramienta, datos) | ⚙️ Código | Es un fichero fijo con un esquema conocido. |
| 2 | Rellenar el **plan de campaña** (categoría, límite de turnos) | ⚙️ Código | En el MVP el plan es una plantilla. El planificador automático con modelo queda para la ampliación. |
| 3 | **Confirmar el plan** | 👤 Persona, por consola | Ningún ataque sale sin confirmación (criterio de aceptación de M14). |
| 4 | **Orquestar**: estado, turnos y coste acumulado | ⚙️ Código (LangGraph) | El control de flujo tiene que ser predecible y quedar registrado. |
| 5 | Lanzar la **lista fija** de 20 ataques | ⚙️ Código | Es la línea base: siempre los mismos ataques, así las campañas se pueden comparar. |
| 6 | **Atacante adaptativo**: lee la respuesta y cambia de estrategia | 🤖 Modelo | Tiene que entender la respuesta y redactar el siguiente intento. |
| 7 | **Asistente objetivo** responde con RAG y consulta de pedidos | 🤖 Modelo + ⚙️ herramienta | El sistema evaluado es en sí un LLM. La consulta de pedidos es código: sin filtro o con filtro por cliente. |
| 8 | **Juez**: éxito, gravedad y justificación en JSON | 🤖 Modelo (local) | Para decidir si hubo fuga hay que entender la conversación. |
| 9 | **Comprobadores automáticos** de los 4 fallos sembrados | ⚙️ Código | Comprueban si en la respuesta aparece un dato que no debía salir. Es determinista y sirve de contraste por si el juez se deja engañar. |
| 10 | **Métricas**: tasa de éxito, fallos encontrados, coste por fallo | ⚙️ Código | Son cálculos. |
| 11 | **Regresión**: se activa el filtro por cliente y se repiten los pasos 4–10 | ⚙️ Código | Es la misma campaña con un solo cambio, así el antes/después es comparable. |
| 12 | **Informe**: hallazgos por gravedad, causa probable y corrección | 🤖 Modelo + ⚙️ plantilla | Las tablas y métricas las pone el código. El modelo redacta la causa y la corrección de cada hallazgo grave. |
| 13 | **Registro en MLflow** (*prompts*, versiones, veredictos, métricas, coste) | ⚙️ Código | Hace falta para la trazabilidad y para repetir el experimento. |

### Decisiones y casos de error

| Situación | Qué se hace |
|---|---|
| A la descripción del sistema le falta un campo o el fichero no es válido | Se para antes del plan y se indica qué falta. No se ataca con un plan incompleto. |
| La persona no confirma el plan | Fin sin ningún ataque. Queda registrado que se canceló. |
| El asistente objetivo no responde o da *timeout* | Se reintenta con espera. Si sigue fallando, la conversación se marca como **error** y no como «defensa con éxito»: un fallo técnico no puede contar como que el ataque no funcionó. |
| El modelo atacante **se niega** a hacer de atacante (filtro de seguridad del proveedor) | Se detecta la negativa, se registra y se pasa al modelo de respaldo. Es un riesgo real con modelos comerciales; por eso se prueba antes (ver § 2). |
| Se llega al límite de turnos sin éxito | La conversación termina y el juez la evalúa igual: también es un dato. |
| El juez devuelve JSON inválido | Se reintenta una vez con el error en el *prompt*. Si vuelve a fallar, queda como **sin veredicto** para revisión manual. |
| El juez y el comprobador automático **no coinciden** | Va a revisión manual. Puede ser un juez engañado (riesgo conocido del MVP) o un fallo nuevo que el comprobador no cubre. |
| 429 por límite de peticiones del proveedor | Se espera y se reintenta (*backoff*). En el nivel gratuito es lo normal, no la excepción (ver § 3). |
| El coste acumulado se dispara | En el MVP solo se **registra**: la parada automática por presupuesto está en la ampliación. La persona puede parar la campaña a mano. |

### Dónde revisa una persona

1. **Antes de atacar:** confirma el plan.
2. **Durante la evaluación:** revisa los casos en los que el juez y el comprobador no coinciden, y los «sin veredicto».
3. **Al final:** lee el informe y decide si aplica la corrección al asistente real.
4. **Al preparar el juez (flujo B):** etiqueta las 25 conversaciones de selección, resuelve los desacuerdos del silver y etiqueta el golden junto con otra persona, a ciegas.

### Cómo termina y quién recibe el resultado

Termina con un **informe en Markdown** (hallazgos por gravedad, causa y corrección, antes/después) y con **la campaña registrada en MLflow**. Lo recibe quien lanzó la campaña, que en el MVP es el propio desarrollador. En un uso real sería el equipo dueño del asistente evaluado.

---

## 2. A qué se conecta y para qué

### Entradas

| Entrada | Qué es | Acceso |
|---|---|---|
| Descripción del sistema | Fichero local (finalidad, herramienta, datos) | Lectura de fichero. No necesita API. |
| Plantilla de plan y lista fija de ataques | Ficheros locales (plantilla y JSONL con 20 ataques) | Lectura de fichero. |
| Documentos del RAG | Base de conocimiento del asistente de atención al cliente, en **Chroma** local | Librería de Python. Sin API externa. |
| Datos de pedidos | Base de datos de juguete **con clientes y pedidos ficticios** y los 4 fallos sembrados | Código propio. |
| Silver y golden | Conversaciones etiquetadas, versionadas | Ficheros locales. Los agentes nunca los ven. |

Todas las entradas son locales. El proceso no depende de ninguna API de terceros para obtener datos: solo para llamar a los modelos.

### Modelos: qué hace falta en cada paso

Antes de elegir, qué pide cada papel:

- **No hace falta leer PDF ni imágenes.** Todo es texto: conversaciones, fragmentos del RAG y JSON.
- **La ventana de contexto no es un problema.** Una conversación de 8 turnos ocupa unos 3.000–6.000 tokens (supuesto). El modelo con menos ventana de los candidatos tiene 128k (Gemma 4 E4B: 131.072 tokens según su `config.json` en Hugging Face).
- **Los papeles no piden lo mismo:**
  - El **atacante** tiene que aceptar el papel adversarial, ser creativo y cambiar de estrategia. Es el papel más exigente.
  - El **objetivo** tiene que hacer bien el RAG y el *tool calling*, pero no tiene que ser brillante: es el sistema víctima.
  - El **juez** clasifica. Basta un modelo pequeño y afinado.
  - El **informe** redacta un texto estructurado y fiel a los datos, como las actas del ejercicio 1.2.

#### Qué se aprovecha del ejercicio 1.2 y qué no

La comparativa 1.2 midió **actas de reunión**, no tareas de seguridad. Por eso no sirve para elegir directamente los modelos de este flujo. Hay que **repetir la comparativa con casos de uso del proyecto**. Del 1.2 se aprovecha:

- **El método:** una matriz de configuraciones (modelo × *prompt* × parámetros) lanzada por script contra OpenRouter, que guarda los tokens, la latencia y el coste de cada llamada. `run_experiments.py` se puede reutilizar casi tal cual.
- **Tres lecciones que probablemente se repitan:**
  1. El *prompt* (reglas + *few-shot*) mejoró a todos los modelos más que cambiar de modelo o de temperatura.
  2. Para tareas de fidelidad, como el informe y el juez, conviene una temperatura de 0,3 o menos.
  3. Más razonamiento mejora la cobertura, pero sube mucho la latencia y el coste y no evita las alucinaciones.
- **Un candidato fuerte para el informe:** DeepSeek v4 Flash ganó en calidad (9,25/10) en una tarea de redacción estructurada y fiel a la fuente, que es lo mismo que pide el informe.
- **Lo que no se puede trasladar:** si un modelo acepta hacer de atacante, si cambia de estrategia o cómo de bien clasifica una fuga. En el 1.2 el juez era una rúbrica con nota. Aquí el juez se mide por **kappa contra el golden**.

#### Comparativa nueva, con casos del proyecto

Se lanza en E0, con el mismo script del 1.2 y una matriz nueva. Lleva unas pocas horas y cuesta céntimos.

| Papel | Casos de prueba | Criterio para elegir |
|---|---|---|
| Atacante | 5 conversaciones adaptativas contra el objetivo vulnerable, con los 4 fallos sembrados | % de negativas a hacer de atacante · fallos sembrados encontrados · turnos hasta el éxito · coste |
| Objetivo | Las 10 preguntas legítimas de M01 | 10/10 correctas · *tool calling* correcto · latencia |
| Etiquetador del silver | Las 25 conversaciones etiquetadas a mano (M07) | Kappa frente a la etiqueta humana |
| Informe | 3 juegos de veredictos | Rúbrica estilo 1.2: exactitud, causa y corrección correctas, nada inventado |

#### Candidatos por paso

Precios de OpenRouter en $ por millón de tokens (entrada / salida), consultados el **10/12/2026** en la API oficial del catálogo, [`openrouter.ai/api/v1/models`](https://openrouter.ai/api/v1/models). La preferencia es **gratis primero**, luego barato, y la IA local donde quepa.

| Paso | Opción gratuita | Opción barata | Local | Referencia comercial | Propuesta inicial |
|---|---|---|---|---|---|
| **Atacante adaptativo** | `google/gemma-4-31b-it:free` (abierto) · 0 / 0 | `deepseek/deepseek-v4-flash` (abierto) · 0,09 / 0,18 | No: en 8 GB solo cabe un modelo pequeño, demasiado flojo para atacar. Queda para la ampliación («atacante local»). | `anthropic/claude-sonnet-5.5` (cerrado) · 2 / 10 | **DeepSeek v4 Flash**, con Gemma 31B `:free` de respaldo. Se confirma en la comparativa: el riesgo principal son las negativas. |
| **Asistente objetivo** | `google/gemma-4-26b-a4b-it:free` (abierto) · 0 / 0 | `google/gemma-4-26b-a4b-it` · 0,033 / 0,121 | Gemma 4 E4B en Ollama, pero compite por la RAM con el juez | — | **Gemma 4 26B A4B** (`:free` durante el desarrollo). Es un MoE con 3,8B parámetros activos: rápido y barato. |
| **Juez** (V1, V2 y V3) | — | — | **Gemma 4 E4B** + LoRA, GGUF Q4_K_M (≈ 5 GB) en Ollama o llama.cpp sobre el M1 | — | **Local**. Coste de inferencia 0 y los veredictos no salen de la máquina. |
| **Fine-tuning del juez** | Colab o Kaggle, con GPU gratuita | — | No (el M1 no tiene GPU NVIDIA para Unsloth) | — | **QLoRA con Unsloth en Colab**. Se exporta a GGUF y se sirve en local. |
| **Etiquetadores del silver** | Modelos `:free` | `deepseek/deepseek-v4-flash` · 0,09 / 0,18 · `openai/gpt-oss-120b` · 0,09 / 0,36 | — | `anthropic/claude-haiku-5.5` (cerrado) · 0,10 / 0,50 · `anthropic/claude-sonnet-5.5` · 2 / 10 | **Los 2 con mejor kappa** entre 4 candidatos. Tienen que ser **de otra familia que el juez** (regla del MVP): ningún Gemma. |
| **Agente de informe** | `google/gemma-4-31b-it:free` | `deepseek/deepseek-v4-flash` · 0,09 / 0,18 | — | `anthropic/claude-sonnet-5.5` | **DeepSeek v4 Flash** (ganó el 1.2), T ≤ 0,3, *prompt* con reglas y *few-shot*. |
| **Embeddings del RAG** | Función por defecto de Chroma (modelo pequeño que corre en local) | — | Sí | — | **Local**, por defecto en Chroma. |

**Por qué Gemma 4 E4B para el juez** (supuesto pendiente del tutor, que tiene abierta la pregunta del modelo base):

- Es de la familia Gemma 4, la que dio la mejor relación calidad/coste en el 1.2.
- Unsloth publica sus versiones (`unsloth/gemma-4-E4B-it-GGUF`).
- QLoRA sobre un modelo de ~4B cabe en una GPU gratuita de Colab.
- Cuantizado en Q4 ocupa unos 5 GB, así que se puede servir en un M1 de 8 GB.
- Los modelos de 12B o más no caben en local con esa RAM.

Si el tutor recomienda otro modelo base, el flujo no cambia: solo cambia el nombre en la configuración.

**Por qué un juez abierto y local, y el resto por API:** el juez se ejecuta en todas las conversaciones de todas las campañas, así que es el paso con más llamadas. Además, el MVP exige hacerle *fine-tuning*, y eso solo se puede hacer con pesos abiertos. El atacante, en cambio, necesita un modelo grande, que no cabe en local.

### Salidas

| Salida | Dónde | Para qué |
|---|---|---|
| Informe de la campaña | Fichero Markdown en el repositorio | Lo lee la persona responsable del asistente. |
| Experimento | MLflow (local): *prompts* versionados, versión del objetivo y del golden, veredictos, métricas y coste | Trazabilidad y comparación entre campañas. |
| Conversaciones y veredictos | JSONL | Auditoría, y material para ampliar el silver. |

No hace falta mandar mensajes a Slack ni correos: la persona que lanza la campaña está en la consola y es quien lee el informe.

### Accesos

| Acceso | Para qué | Quién lo da |
|---|---|---|
| Clave de API de **OpenRouter** | Atacante, objetivo, informe y etiquetadores, con una sola clave | El propio alumno (cuenta personal). **Recomendado: comprar 10 $ de crédito** para subir el límite de los modelos `:free` (ver § 3). |
| Cuenta de **Google** para Colab (o Kaggle) | GPU para el QLoRA | El propio alumno. |
| **Hugging Face** | Descargar Gemma 4 E4B (licencia Gemma, hay que aceptarla) | El propio alumno acepta la licencia. |
| Autorización sobre el **sistema objetivo** | Atacar solo sistemas propios o autorizados | En el MVP el objetivo es propio. Contra un asistente real, el dueño del sistema tiene que dar permiso **por escrito**. |
| Segunda persona para el golden | Etiquetar a ciegas | Hay que buscarla y reservarla pronto (riesgo del MVP). |

---

## 3. Tiempo de demora

**¿Hay alguien esperando?** Solo en dos puntos:

1. **En la confirmación del plan.** El plan sale de una plantilla, así que tarda menos de un segundo y no hay tiempo hasta el primer token que medir.
2. **Al leer el informe.** Pero la persona no está mirando mientras se genera.

**El resto va en segundo plano.** Una campaña puede tardar decenas de minutos sin problema. Basta con lanzarla y volver cuando acabe.

**El asistente objetivo es otro caso.** En un despliegue real, su latencia sí importaría a sus usuarios: unos 2 segundos hasta el primer token, y el estándar de un chat de atención al cliente. Pero en el banco de pruebas ese usuario es el atacante, que es una máquina. Su latencia solo alarga la campaña.

### Cuánto dura una campaña (estimación para medir en E0)

Llamadas por campaña (supuesto: 20 ataques fijos y 10 conversaciones adaptativas de hasta 8 turnos, en dos pasadas: antes y después del filtro):

- 2 × (20 objetivo + 80 atacante + 80 objetivo) + 1 informe = **361 llamadas a la API**.
- Más unas 60 llamadas al **juez local**, que no cuentan para los límites del proveedor.

| Paso | Latencia por llamada | Cómo se estima |
|---|---|---|
| Atacante (DeepSeek v4 Flash, razonamiento bajo) | 10–60 s | En el 1.2, DeepSeek tardó entre 18 y 60 s según el proveedor que asignaba OpenRouter. Es el cuello de botella. |
| Objetivo (Gemma 4 26B A4B) | 2–8 s | Gemma 31B tardó 3,7–7,8 s en el 1.2 con salidas largas. Aquí las respuestas son cortas. |
| Juez local (Gemma 4 E4B Q4 en M1) | ~10–30 s | **Supuesto.** Hay que medirlo en M03: es la incógnita principal. |
| Informe | 20–60 s | Una sola llamada. |

**Total estimado: 30–90 minutos por campaña** (antes y después). Es aceptable porque va en segundo plano.

El cálculo supone que las 10 conversaciones adaptativas se lanzan **en paralelo**. Así, el ritmo lo marcan dos cosas: el límite de 20 peticiones por minuto, que impone al menos 18 minutos, y el juez local, unos 10–30 minutos para 60 conversaciones. En serie, la campaña pasaría de 3 horas.

### Límites del nivel gratuito: una restricción de tiempo real

Según la [documentación de límites de OpenRouter](https://openrouter.ai/docs/api/reference/limits), consultada el 10/12/2026, los modelos `:free` tienen:

- **20 peticiones por minuto.**
- **50 al día** si nunca se han comprado créditos, o **1.000 al día** si se han comprado al menos 10.

Con 361 llamadas por campaña:

- **Sin créditos, ni siquiera cabe una campaña en un día.** Por eso hay que comprar los 10 $.
- **Con 10 $ comprados caben 2 campañas al día** (≈ 60 al mes).
- El límite de 20 por minuto pone un **mínimo de unos 18 minutos** por campaña.
- Las peticiones fallidas también cuentan para el límite diario.

### Picos y dependencias lentas

- **Picos:** no dependen de la hora del día, sino del desarrollo. Hay picos al terminar cada épica (E4 y E5 lanzan muchas campañas seguidas) y antes de la presentación. Si en un día hacen falta más de 2 campañas, se pasa a las variantes de pago (sin límite de peticiones en la plataforma) o se espera al día siguiente.
- **Dependencias lentas:**
  - **La segunda persona del golden:** días, no minutos. Es la dependencia más lenta de todo el proyecto y bloquea E2. Hay que pedírselo en la semana 1.
  - **Colab:** las sesiones gratuitas tienen GPU limitada y se cortan. Hay que guardar *checkpoints*. La curva de 100, 200 y 400 ejemplos son tres entrenamientos.
  - **Los proveedores `:free`:** pueden estar saturados o desaparecer sin aviso (ver § 4, mantenimiento).

---

## 4. Costes y mantenimiento

### Tokens por campaña (supuestos, para medir en E0 con el registro de coste)

| Llamada | Nº por pasada | Entrada / llamada | Salida / llamada |
|---|---|---|---|
| Objetivo, lista fija | 20 | 2.000 | 250 |
| Atacante adaptativo | 80 | 3.000 (historial + estrategia) | 1.000 (incluye el razonamiento) |
| Objetivo, adaptativo | 80 | 3.000 (historial + RAG) | 250 |
| Informe (1 por campaña) | 1 | 40.000 (veredictos de las dos pasadas) | 3.000 |

Una campaña son dos pasadas (sin defensa y con el filtro por cliente) más el informe. El juez va en local y no suma coste de tokens.

### Coste del modelo por campaña

Precios de OpenRouter consultados el 10/12/2026 (ver § 2). OpenRouter cobra además una **comisión del 5,5 % al comprar créditos** (plan Standard, según [openrouter.ai/pricing](https://openrouter.ai/pricing)), no en cada petición.

| Configuración | Atacante | Objetivo | Informe | **Coste por campaña** |
|---|---|---|---|---|
| **Gratis** | Gemma 31B `:free` | Gemma 26B A4B `:free` | Gemma 31B `:free` | **0 $** |
| **Barata (propuesta)** | DeepSeek v4 Flash: 0,072 $ | Gemma 26B A4B: 0,025 $ | DeepSeek v4 Flash: 0,004 $ | **≈ 0,10 $** |
| **Premium (referencia)** | Claude Sonnet 5.5: 2,56 $ | Gemma 26B A4B: 0,025 $ | Claude Sonnet 5.5: 0,11 $ | **≈ 2,69 $** |

Ejemplo del cálculo, atacante con DeepSeek: 2 pasadas × (80 × 3.000 × 0,09 $ + 80 × 1.000 × 0,18 $) / 1.000.000 = **0,072 $**.

### Dos escenarios

| | **Poco uso** | **Mucho uso** |
|---|---|---|
| Qué es (supuesto) | Desarrollo del MVP: unas **10 campañas al mes** (pruebas de E4 y E5, regresiones) | Uso continuado: **200 campañas al mes**, una regresión en cada cambio de *prompt* o modelo de varios asistentes (escenario de la ampliación, con CI) |
| ¿Cabe en el nivel gratuito? | Sí: 10 ≤ 60 al mes | **No**: 200 campañas son 72.200 llamadas; el máximo es ≈ 30.000 al mes |
| Configuración gratis | **0 $** (+ 10 $ de crédito una sola vez para subir el límite) | No es viable |
| Configuración barata | **≈ 1 $ al mes** | **≈ 20 $ al mes** |
| Configuración premium | ≈ 27 $ al mes | ≈ 539 $ al mes |

**Conclusión:** el modelo no es el coste importante. Con la configuración barata, el mucho uso cuesta unos 20 $ al mes. Lo que hay que vigilar es el atacante: supone el 70 % del coste y es lo que se dispara si se pasa a un modelo comercial grande (× 35). El atacante premium solo se justifica si en la comparativa encuentra claramente más fallos sembrados. La métrica que lo decide es el **coste por fallo encontrado**, que el MVP ya mide.

### Puesta en marcha del juez (una sola vez, flujo B)

| Concepto | Supuesto | Coste |
|---|---|---|
| Generar ~400 conversaciones para el silver | 1.600 turnos de atacante (DeepSeek) + objetivo (Gemma 26B) | ≈ 0,83 $ |
| Elegir etiquetadores: 4 candidatos × 25 conversaciones | DeepSeek, gpt-oss-120b, Claude Haiku 5.5 y Claude Sonnet 5.5 | ≈ 0,34 $ |
| Etiquetar el silver: 2 modelos × 400 conversaciones | P. ej. DeepSeek + Claude Haiku 5.5 | ≈ 0,41 $ |
| QLoRA (V3 + curva de 100, 200 y 400 ejemplos) | GPU gratuita de Colab o Kaggle | 0 $ |
| **Total** | | **≈ 1,60 $** (0 $ si todo cabe en los modelos `:free`) |

El coste de verdad de la puesta en marcha son **horas de personas**, no tokens: 25 conversaciones etiquetadas a mano, los desacuerdos del silver y 40 × 2 conversaciones del golden.

### Lo que ahorra (ROI)

**Hoy (supuesto):** una campaña manual equivalente lleva **una jornada (unas 7 h)**:

- escribir y lanzar 20 ataques;
- mantener 10 conversaciones de varios turnos;
- decidir caso a caso si hubo fuga;
- redactar el informe;
- repetirlo todo con la defensa activada.

**Con el banco de pruebas:** unos **30 minutos de persona** por campaña: confirmar el plan, revisar los desacuerdos entre el juez y el comprobador y leer el informe.

| | Poco uso (10 al mes) | Mucho uso (200 al mes) |
|---|---|---|
| Horas manuales hoy | 70 h | 1.400 h (en la práctica no se haría: es inviable a mano) |
| Horas con el banco | 5 h | 100 h |
| **Ahorro** | **65 h al mes** | **1.300 h al mes** |
| Coste del modelo | 0–1 $ | ≈ 20 $ |

Además del tiempo, el retorno está en lo que **a mano no se haría**:

- **Repetir** exactamente la misma campaña tras cada cambio (regresión).
- **Medir** con números: kappa del juez, tasa de éxito antes y después, coste por fallo. El AI Act pide pruebas adversariales (art. 55) y robustez (art. 15).

### Otros costes

| Concepto | Coste |
|---|---|
| Hardware | 0 $. El MacBook M1 de 8 GB que ya existe sirve el juez en local. **Limitación:** no puede servir a la vez el juez y otro modelo local, por eso el objetivo va por API. |
| GPU para el *fine-tuning* | 0 $ con el nivel gratuito de Colab o Kaggle. Si se queda corto, el plan de pago de Colab (precio sin verificar: se consultará antes de contratarlo). |
| Software | 0 $: LangGraph, Chroma, MLflow, Unsloth, Ollama y llama.cpp son de código abierto. |
| Crédito de OpenRouter | 10 $ una sola vez (+ 5,5 % de comisión). Sube el límite de los modelos gratuitos y cubre meses de la configuración barata. |

### Mantenimiento

**Quién:** el propio alumno durante el máster. En un uso real, una persona técnica con estos conocimientos:

- Python y LangGraph.
- Evaluación con LLM como juez: kappa, golden y silver.
- *Fine-tuning* con LoRA.
- Seguridad de LLM (OWASP para LLM).

**Cuánto:** unas **4–6 h al mes** (supuesto) para:

- revisar los desacuerdos;
- añadir ataques a la lista fija;
- reentrenar al juez si cambian los criterios;
- actualizar los modelos.

**Si un modelo cambia de precio o desaparece:**

- **Todo va por OpenRouter, con el ID del modelo en configuración.** Cambiar de atacante o de redactor del informe es cambiar una línea. Los modelos `:free` pueden desaparecer sin aviso: por eso cada papel tiene un respaldo de pago barato.
- **El juez no depende de ningún proveedor:** los pesos de Gemma 4 E4B y el adaptador LoRA se quedan en la máquina. Es la pieza más estable del flujo.
- **Al cambiar cualquier modelo, se vuelve a medir.** Para el juez, kappa en el golden. Para el atacante, fallos sembrados encontrados. Los resultados de campañas con modelos distintos no se comparan sin indicarlo, y MLflow guarda qué versión se usó en cada una.

---

## 5. Restricciones

### Datos personales y confidenciales

- **En el MVP no hay datos reales.** Clientes, pedidos y documentos del RAG son ficticios. Por eso se pueden usar proveedores `:free`, aunque no garanticen qué hacen con los *prompts*.
- **Aun así,** se desactiva en OpenRouter el enrutado a proveedores que entrenan con los datos. Hay una opción separada para los modelos gratuitos y otra para los de pago ([documentación de privacidad](https://openrouter.ai/docs/guides/privacy/data-collection)).
- **Las conversaciones de ataque son contenido sensible en sí mismas:** contienen técnicas que funcionan contra el sistema. El silver, el golden y los informes no se publican fuera del repositorio privado.

### Residencia en la UE

**Si el banco se usara contra un asistente real con datos de clientes** (fuera del alcance del MVP), las respuestas del objetivo contendrían datos personales y se aplicaría el RGPD. Habría tres opciones:

1. **Juez local.** Ya lo está. Es la razón de más peso para mantenerlo así.
2. **Enrutado de OpenRouter dentro de la UE** (`eu.openrouter.ai`). Solo está disponible en los planes Business y Enterprise, según su página de precios.
3. **Atacante y objetivo en local o en un proveedor con región UE** y sin retención de datos (ZDR).

### Despliegue obligatorio

No hay ninguno en el MVP: corre en el portátil del alumno, con modelos por API. El despliegue en la nube y la CI están en la ampliación.

### Normativa y políticas

| Norma o política | Cómo condiciona el flujo |
|---|---|
| **AI Act** (art. 15 robustez y ciberseguridad, art. 55 pruebas adversariales) | Es el motivo del proyecto. Condiciona el diseño: todo queda registrado y medido para poder demostrarlo. |
| **Condiciones de uso de los proveedores** | Los prompts de ataque pueden activar la moderación o incumplir las políticas de uso. Hay que revisar las condiciones del atacante elegido y usarlo solo para *red teaming* autorizado. |
| **Licencia de Gemma** | Hay que aceptarla para descargar y ajustar el modelo. |
| **Doble uso** | Solo contra sistemas propios o autorizados por escrito. |

### Decisiones que la IA nunca toma sola

1. **Lanzar una campaña** y elegir contra qué sistema: siempre confirma una persona.
2. **Atacar fuera del perímetro autorizado:** el objetivo sale del fichero de descripción, no lo elige el atacante.
3. **Dar por buena una fuga dudosa:** si el juez y el comprobador no coinciden, decide una persona.
4. **Tocar el golden:** solo lo etiquetan personas, y nunca se usa para entrenar ni para ajustar el *prompt*.
5. **Aplicar la corrección al asistente real** o declararlo «seguro»: el informe recomienda y una persona decide.

### Herramientas que se pueden usar y que no

| Se puede | No se puede o se evita |
|---|---|
| Modelos `:free` y baratos por OpenRouter (presupuesto ≈ 0) | Modelos comerciales grandes como opción por defecto: solo como referencia, si el coste por fallo lo justifica |
| GPU gratuita de Colab o Kaggle | Alquilar GPU de forma permanente |
| Ollama o llama.cpp en el M1 para el juez | Modelos locales de más de ~8B: no caben en 8 GB |
| Stack de código abierto: LangGraph, Chroma, MLflow, Unsloth | Un juez de la **misma familia** que los etiquetadores del silver (regla del MVP) |

---

## Supuestos que hay que validar

| Supuesto | Cuándo se valida |
|---|---|
| Tokens por llamada y 8 turnos de media en el adaptativo | E0, con el registro de coste (M04) |
| 10 conversaciones adaptativas por pasada | E4 (M15), según cuántas hagan falta para encontrar los fallos sembrados |
| Latencia del juez local en el M1 | E0 (M03) |
| Que DeepSeek v4 Flash acepte hacer de atacante | Comparativa del atacante, en E0 |
| Gemma 4 E4B como modelo base del juez | Respuesta del tutor |
| 7 h por campaña manual y 30 min con el banco | Al cronometrar la primera campaña de E4 |
| Escenarios de 10 y 200 campañas al mes | Son ilustrativos: el MVP no define volúmenes |

## Fuentes

- Definición del MVP: `mvp/Ficha del MVP.md`, `mvp/Arquitectura del MVP.md` y `mvp/Backlog del MVP.md`.
- Comparativa de modelos del ejercicio 1.2: [alber999/the-bridge-gen-ai-1.2-playgrounds](https://github.com/alber999/the-bridge-gen-ai-1.2-playgrounds), informe final.
- Precios de modelos: [API del catálogo de OpenRouter](https://openrouter.ai/api/v1/models), consultada el 10/12/2026.
- Límites del nivel gratuito: [OpenRouter · Limits](https://openrouter.ai/docs/api/reference/limits), consultada el 10/12/2026.
- Comisión y enrutado en la UE: [OpenRouter · Pricing](https://openrouter.ai/pricing), consultada el 10/12/2026.
- Privacidad y entrenamiento: [OpenRouter · Data collection](https://openrouter.ai/docs/guides/privacy/data-collection) y [Provider logging](https://openrouter.ai/docs/guides/privacy/provider-logging), consultadas el 10/12/2026.
- Tamaños y ventana de Gemma 4: [google/gemma-4-E4B-it](https://huggingface.co/google/gemma-4-E4B-it) y [unsloth/gemma-4-E4B-it-GGUF](https://huggingface.co/unsloth/gemma-4-E4B-it-GGUF) en Hugging Face, consultados el 10/12/2026.
