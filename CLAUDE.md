# Ejercicio 1.3 · Flujo de trabajo del MVP

Ejercicio del máster de IA generativa (The Bridge, módulo 1.3 "Modelos abiertos y cerrados").
Consiste en **planificar de principio a fin el flujo de trabajo del proyecto MVP** (futuro Capstone): no se programa la solución, se diseña y se justifica.

Todo el ejercicio se hace sobre las especificaciones reales del MVP. Nada de ejemplos genéricos.

## Recursos

| Recurso | Ubicación | Uso |
|---|---|---|
| Enunciado | `./enunciado/enunciado.md` (original en HTML en la misma carpeta) | Qué se pide. Es la referencia para saber si la entrega está completa. |
| Definición del MVP | `./mvp/` | De dónde sale todo el contenido de la entrega. Léelo antes de proponer nada. |
| Comparativa de modelos (ejercicio 1.2) | https://github.com/alber999/the-bridge-gen-ai-1.2-playgrounds | Comparativa previa de modelos para generar actas automáticas de reuniones. Base para elegir y justificar modelos. |

## Qué tiene que cubrir la entrega

Según el enunciado, la entrega analiza el flujo del MVP en cinco bloques:

1. **Pasos lógicos**: qué dispara el proceso, qué pasos hace código determinista y cuáles un modelo, decisiones y casos de error (dato que falta, documento inesperado), dónde revisa una persona y cómo acaba el proceso y quién recibe el resultado.
2. **Conexiones**: entradas (y si tienen API), modelos por paso (abierto o cerrado; API del fabricante, proveedor de inferencia o local; si necesita leer PDF o imágenes; si el texto cabe en la ventana de contexto; si basta un modelo pequeño), salidas, y accesos (cuentas, permisos, claves de API y quién los da).
3. **Tiempo de demora**: si hay alguien esperando o va en segundo plano, tiempo hasta el primer token y hasta la respuesta completa, picos de uso, dependencias lentas.
4. **Costes y mantenimiento**: tokens × precio × ejecuciones al mes, **con al menos dos escenarios (poco uso y mucho uso)**; horas de personas que se ahorran (ROI); otros costes; quién lo mantiene y qué pasa si el modelo cambia de precio o desaparece.
5. **Restricciones**: datos personales o confidenciales, residencia en la UE, despliegue obligatorio en la empresa, normativa, decisiones que la IA nunca toma sola, herramientas permitidas.

Además: **un diagrama del flujo**. El ejemplo de pre-auditoría de facturas del enunciado sirve de modelo de nivel de detalle y de formato.

## Pautas

- Escribe en español.
- No inventes datos del MVP (volúmenes, usuarios, herramientas de la empresa, restricciones). Si `./mvp/` no lo dice, pregunta o márcalo como supuesto explícito.
- Los precios de modelos se verifican en la página oficial de precios del proveedor, citando la fuente y la fecha de consulta. No los saques de memoria.
- Las elecciones de modelo se apoyan en la comparativa del ejercicio 1.2 cuando aplique.
- Separa siempre lo determinista (código) de lo que necesita un modelo, como hace el ejemplo de facturas.

## Diagramas

- Mermaid dentro del markdown: es la opción por defecto porque es versionable y se ve en GitHub.
- draw.io con el MCP instalado, cuando el diagrama necesite más detalle visual. Exporta también una imagen para que se vea desde el markdown.
- Whiteboard de Claude, para bocetos y para iterar rápido.
