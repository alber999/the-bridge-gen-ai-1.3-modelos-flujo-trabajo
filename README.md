# Ejercicio 1.3 · Flujo de trabajo del MVP

Planificación de principio a fin del MVP del Capstone, el **banco de pruebas multiagente de seguridad para asistentes de IA**. Cubre:

- los pasos lógicos;
- las conexiones y los modelos;
- la demora;
- los costes en dos escenarios y el ROI;
- las restricciones;
- los diagramas del flujo.

🌐 **Entrega navegable:** [ver en GitHub Pages](https://alber999.github.io/the-bridge-gen-ai-1.3-modelos-flujo-trabajo/entrega.html) · fuente: [`entrega.html`](entrega.html). Tiene tema claro y oscuro, diagramas ampliables y una calculadora de costes.
📄 **Versión en texto:** [`entrega.md`](entrega.md)

| Ruta                            | Contenido                                                                          |
| ------------------------------- | ---------------------------------------------------------------------------------- |
| `entrega.html`                  | La entrega navegable, con los dos diagramas incrustados                            |
| `entrega.md`                    | La entrega en Markdown, con los diagramas en SVG y Mermaid                         |
| `diagramas/*.drawio`            | Diagramas editables en [draw.io](https://app.diagrams.net/): flujo A y flujo B     |
| `diagramas/*.svg`               | Exportación de los diagramas a imagen                                              |
| `scripts/diagramas.py`          | Genera los `.drawio`, los `.svg` y `entrega.html` desde una sola especificación    |
| `scripts/plantilla_entrega.html` | Plantilla de `entrega.html`                                                        |
| `enunciado/`                    | Enunciado del ejercicio                                                            |
| `mvp/`                          | Definición del MVP: ficha, arquitectura y backlog                                  |

Para regenerar los diagramas y la página después de cambiar el flujo:

```bash
python3 scripts/diagramas.py
```

Los precios se consultaron el 10/12/2026 en las fuentes oficiales citadas en la entrega. La comparativa de modelos de partida es la del [ejercicio 1.2](https://github.com/alber999/the-bridge-gen-ai-1.2-playgrounds).
