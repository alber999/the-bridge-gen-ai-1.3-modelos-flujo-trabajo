# 📋 Ejercicio de flujo de trabajo

Hemos visto brevemente cómo podemos interactuar con servicios desplegados. Esta entrega será algo más reflexiva sobre el proyecto ejemplo o el proyecto candidato que tengáis para vuestro proyecto final (Capstone).

Nos iremos poco a poco adentrando en la forma en la que construiremos nuestros proyecto, con ejemplos sencillos e incrementales, pero primeramente deberemos planificar la tarea.

- **¿De dónde viene la información?** En el caso de transcripciones de Gemini podremos acceder a estas vía Google Drive o el correo que nos notifica que está lista la transcripción. Ese será nuestro punto de partida.
- **¿Cómo se estructura nuestro prompt?** Será una plantilla, con las instrucciones que hayamos trabajado previamente, configuración de temperatura y top-k/p en el que deberemos incluir el texto que proviene de la transcripción.
- **¿Qué hacemos con el resultado?** Aquí intentad trasladarlo a vuestro caso, si las herramientas que usáis tienen acceso programático (API), si os sirve con un documento de vuelta en Google Drive, si preferís un mensaje en Telegram/Slack/Discord...

El foco de esta entrega es realizar una actividad de la que no nos podremos librar ni siquiera con el vibe coding (veremos lo que es si no os suena): planificar la tarea y necesidades de nuestro proyecto.

Llamémosle *vibe architecting* o *vibe project management* si queréis 🙂

## Tarea

Lo que queremos es que analicéis vuestro planteamiento de principio a fin, describiendo el flujo de acciones necesarias para llevar vuestro proyecto. Os dejamos algunas ideas que deberías considerar:

- **Los pasos lógicos que realizará.** Algunas preguntas para ayudaros:
  - ¿Qué pone en marcha el proceso? Un correo que llega, un fichero nuevo, una hora del día, alguien que pulsa un botón…
  - ¿Qué pasos son siempre iguales y los puede hacer código normal, y cuáles necesitan un modelo porque hay que entender o redactar texto?
  - ¿Hay decisiones por el camino? ¿Qué pasa si falta un dato o si el documento no es el esperado?
  - ¿En qué punto revisa una persona, si lo hace?
  - ¿Cómo termina el proceso y quién recibe el resultado?
- **A qué se tiene que conectar y para qué** (hace falta un modelo, bajarse un fichero, etc.). Pensad en:
  - **Entradas:** de dónde salen los datos (Drive, correo, una base de datos, una web, una hoja de cálculo…) y si esa herramienta permite acceso programático (API).
  - **Modelos:** para cada paso que lo necesite, cuál usaríais, si es abierto o cerrado y dónde se ejecuta: en la API del fabricante, en un proveedor de inferencia o en local. ¿Necesita leer PDF o imágenes? ¿Cabe todo el texto en su ventana de contexto? ¿Hace falta el modelo más potente, o basta uno pequeño y barato?
  - **Salidas:** dónde deja el resultado (un documento, un mensaje en Slack o Telegram, un correo, otra aplicación).
  - **Accesos:** qué cuentas, permisos o claves de API hacen falta, y quién los da.
- **Cuánto tiempo de demora podemos manejar entre nodos.** Pensad en:
  - ¿Hay alguien esperando la respuesta delante de la pantalla, o puede ir en segundo plano?
  - Si hay alguien esperando, ¿cuánto es aceptable hasta que empiece a ver la respuesta (tiempo hasta el primer token) y hasta que la tenga entera?
  - ¿Hay picos de uso, como el fin de mes o un lunes por la mañana?
  - ¿Algún paso depende de otro sistema que tarda, como una transcripción o una aprobación?
- **Costes a asumir y experiencia del equipo/proveedor externo para mantener la solución** (grosso modo, cuánto debería costar algo así). Pensad en:
  - **El modelo:** tokens por ejecución (entrada y salida) × precio × ejecuciones al mes. Podéis usar la calculadora «¿Cuánto cuesta usar un modelo?». Haced al menos dos escenarios: poco uso y mucho uso.
  - **Lo que ahorra:** ¿cuánto tiempo de personas lleva hoy este proceso? Ahí está vuestro retorno de la inversión.
  - **Otros costes:** herramientas, licencias o un servidor si el modelo va en local.
  - **Mantenimiento:** quién lo mantiene (vuestro equipo o un proveedor externo), qué tiene que saber y cuántas horas al mes le llevaría. ¿Qué pasa si el modelo cambia de precio o deja de estar disponible?
- **Restricciones** (información sensible, desplegado en mi empresa, etc.). Pensad en:
  - ¿Hay datos personales, de clientes o confidenciales? ¿Pueden salir de la empresa o de la UE?
  - ¿Tiene que estar desplegado en vuestra empresa o en un proveedor concreto?
  - ¿Hay normativa o políticas internas que lo condicionen?
  - ¿Qué decisiones no debería tomar nunca la IA sola?
  - ¿Qué herramientas podéis usar y cuáles no (por presupuesto, por política de la empresa…)?

En el caso de tener ya un ejemplo como el de las transcripciones del ejercicio anterior, podemos plantear los pasos de la aplicación, por ejemplo:

![Flujo de transcripciones: Obtener transcripción → Completar prompt → Llamar al modelo → Evaluar resultados → Guardarlos](img/diagrama-0.png)

```mermaid
flowchart LR
    A[Obtener transcripción] --> B[Completar prompt] --> C[Llamar al modelo] --> D[Evaluar resultados] --> E[Guardarlos]
```

Para hacer el diagrama podéis usar la herramienta que prefiráis. Algunas opciones:

- [Eraser](https://app.eraser.io/): genera el diagrama a partir de una descripción. Sed concretos con el texto para que no os haga algo demasiado simplista.
- [draw.io](https://app.diagrams.net/): gratuito y sin registro. Se dibuja arrastrando cajas y flechas.
- [Excalidraw](https://excalidraw.com/): pizarra gratuita en el navegador, con aspecto de dibujo a mano. Va bien para un primer boceto.
- [Mermaid Live Editor](https://mermaid.live/): el diagrama se escribe como texto. Un truco: pedid a ChatGPT, Claude o Gemini que os escriba el diagrama en código Mermaid a partir de la descripción de vuestro flujo, y pegadlo aquí para verlo y corregirlo.

Pensad que el demonio está en los detalles. Podemos tomar como ejemplo el flujo de notificación de Slack: alguien envía un mensaje, se notifica a la gente que está en el canal. Sencillo, ¿verdad? Pues si le damos un minuto veréis que se torna en algo más complejo:

![Diagrama de flujo de notificaciones de Slack](img/diagrama-1.png)

[Fuente](https://www.magicbell.com/blog/slack-notifications-flowchart)

## Os dejamos también un ejemplo muy sencillo: pre-auditoría de facturas

> Ejemplo ilustrativo. Las cifras son supuestos para enseñar el razonamiento.

**El proceso:** el departamento financiero revisa a mano todas las facturas antes de pagarlas. Queremos que la IA haga una primera revisión y que las personas solo miren los casos dudosos.

![Flujo de pre-auditoría de facturas](img/diagrama-2.png)

```mermaid
flowchart LR
    A([Llega una factura]) --> B["IA<br/>Lee la factura"]
    B --> C["Se comprueban<br/>las sumas y el IVA"]
    C --> D["IA<br/>La compara con las<br/>normas de gasto"]
    D --> E{¿Todo bien?}
    E -- Sí --> F([Se aprueba])
    E -- Hay dudas --> G["Una persona<br/>la revisa"]
```

### Pasos lógicos

1. Llega una factura en PDF.
2. Se leen sus datos: proveedor, fecha, conceptos e importes.
3. Se comprueban las sumas, el IVA y las reglas fiscales.
4. Se contrasta con las políticas de gasto de la empresa.
5. Si todo cuadra, se aprueba sola; si hay dudas, la revisa una persona.

### A qué se conecta y para qué

- **Buzón o carpeta de facturas:** para recibir los PDF.
- **Un modelo, Gemini 3.5 Flash** (cerrado, por la API de Google en la región de Fráncfort): para leer la factura y contrastarla con las políticas.
- **El documento de políticas de la empresa:** para que el modelo las consulte.
- **Código propio para las sumas y las reglas fiscales**, sin modelo, porque tienen que dar siempre el mismo resultado (determinista).
- **El sistema de pagos:** para marcar la factura como aprobada o pendiente de revisión.

### Tiempo de demora

- Nadie espera delante de la pantalla: las facturas se procesan en segundo plano.
- Basta con que estén revisadas antes del final del día, también en los picos de fin de mes.

### Costes y mantenimiento

- **Modelo:** suponiendo unos 5.000 tokens de entrada y 500 de salida por factura, y 1.000 facturas al mes, sale por unos 12 $ al mes al precio de Gemini 3.5 Flash: 1,50 $ de entrada y 9 $ de salida por millón de tokens, según la [Gemini API](https://ai.google.dev/gemini-api/docs/pricing).
- **Personas:** hoy se revisan a mano las 1.000 facturas, unas 50 horas al mes a 3 minutos cada una. Si solo el 10 % resulta dudoso, son 5 horas.
- **Mantenimiento:** alguien del equipo de finanzas actualiza las políticas, y una persona técnica, interna o externa, mantiene el flujo unas horas al mes.

### Restricciones

- Datos fiscales y personales: tienen que procesarse en la UE.
- Un pago con dudas nunca lo aprueba la IA sola.
- Las reglas fiscales cambian: tienen que estar en el código o en un documento fácil de actualizar, no escondidas en el prompt.

---

Más adelante iremos refinando este planteamiento con cuestiones que surgirán: ¿Qué errores presenta? ¿Qué rendimientos ofrece? Nos fijaremos si podemos identificar casos de evaluación tipo y casos extremos y cuantificar aspectos como los tiempos de respuesta, la calidad subjetiva de la respuesta o el potencial coste de cada interacción.

Aprovechemos este ejercicio para sentar unas buenas bases de proyecto y saber dónde estará nuestro retorno de inversión (ROI).
