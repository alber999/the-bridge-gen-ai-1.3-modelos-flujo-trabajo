# Ejercicio 1.3 · Flujo de trabajo del MVP

Planificación de principio a fin del MVP del Capstone, el **banco de pruebas multiagente de seguridad para asistentes de IA**. Cubre:

- los pasos lógicos;
- las conexiones y los modelos;
- la demora;
- los costes en dos escenarios y el ROI;
- las restricciones;
- los diagramas del flujo.

🌐 **Entrega navegable:** [ver en GitHub Pages](https://alber999.github.io/the-bridge-gen-ai-1.3-modelos-flujo-trabajo/entrega.html) · fuente: [`entrega.html`](entrega.html). Tiene tema claro y oscuro, diagramas ampliables, una calculadora de costes y está en español e inglés: sale en el idioma del navegador (inglés si no es ninguno de los dos) y se puede cambiar con el selector ES / EN de la cabecera.
📄 **Versión en texto:** [`entrega.md`](entrega.md)
✏️ **Diagramas en draw.io:** [flujo A · campaña](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Falber999%2Fthe-bridge-gen-ai-1.3-modelos-flujo-trabajo%2Fmain%2Fdiagramas%2Fflujo-a-campana.drawio) · [flujo B · preparar el juez](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Falber999%2Fthe-bridge-gen-ai-1.3-modelos-flujo-trabajo%2Fmain%2Fdiagramas%2Fflujo-b-juez.drawio). Se abren desde este repositorio, así que siempre muestran la última versión.

[![Portada de la entrega: la campaña contada con el scroll](img/captura-portada.png)](https://alber999.github.io/the-bridge-gen-ai-1.3-modelos-flujo-trabajo/entrega.html)

*La portada cuenta la campaña en 7 capítulos que avanzan con el scroll. Aquí, el capítulo 4: atacantes, asistente objetivo, juez local, comprobadores y persona que revisa.*

![Calculadora de costes con supuestos editables](img/captura-costes.png)

*Calculadora de costes: campañas al mes, configuración de modelos y supuestos editables.*

| Ruta                            | Contenido                                                                          |
| ------------------------------- | ---------------------------------------------------------------------------------- |
| `entrega.html`                  | La entrega navegable, en español e inglés, con los dos diagramas incrustados       |
| `entrega.md`                    | La entrega en Markdown, con los diagramas en SVG y Mermaid                         |
| `diagramas/*.drawio`            | Diagramas editables en [draw.io](https://app.diagrams.net/): flujo A y flujo B     |
| `diagramas/*.svg`               | Exportación de los diagramas a imagen                                              |
| `diagramas/*.en.*`              | Los mismos diagramas en inglés                                                     |
| `img/`                          | Capturas de la página para este README                                             |
| `scripts/diagramas.py`          | Genera los `.drawio`, los `.svg` y `entrega.html` desde una sola especificación, y el anexo del backlog en los dos formatos a partir de `mvp/Backlog del MVP.md` |
| `scripts/plantilla_entrega.html` | Plantilla de `entrega.html`                                                        |
| `scripts/traduccion_en.json`    | Traducción al inglés de la página y de los diagramas                               |
| `enunciado/`                    | Enunciado del ejercicio                                                            |
| `mvp/`                          | Definición del MVP: ficha, arquitectura y backlog                                  |

Para regenerar los diagramas y la página después de cambiar el flujo:

```bash
python3 scripts/diagramas.py
```

Si se cambia o se añade un texto en la plantilla o en los diagramas, hay que añadir su traducción en `scripts/traduccion_en.json`. El script avisa de los textos de la plantilla que no la tienen, y se para si falta la de un texto de los diagramas.

El anexo del backlog de `entrega.md` (entre las marcas `<!-- backlog:… -->`) lo rehace el script: no se edita a mano. Para citar una épica o historia en `entrega.md` basta con escribir `[M03](#m03)`; el script le pone el título que se ve al pasar el ratón. En la plantilla, la cita es `<a class="bl" href="#bl-m03">M03</a>`.

Los precios se consultaron el 10/12/2026 en las fuentes oficiales citadas en la entrega. La comparativa de modelos de partida es la del [ejercicio 1.2](https://github.com/alber999/the-bridge-gen-ai-1.2-playgrounds).
