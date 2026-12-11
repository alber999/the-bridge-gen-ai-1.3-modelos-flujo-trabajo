# Pendiente

Mejoras propuestas para la entrega, ordenadas por el valor que aportan.

## 1. Medir en lugar de suponer

- [ ] Lanzar la «comparativa nueva» con casos del proyecto (ver `entrega.md` § 2), reutilizando `run_experiments.py` del ejercicio 1.2 y una matriz nueva.
- [ ] Sustituir por datos medidos los supuestos de la entrega:
  - tokens por llamada;
  - latencia del juez local en el M1;
  - % de negativas del atacante (¿acepta DeepSeek v4 Flash hacer de atacante?).
- Requiere una clave de OpenRouter con saldo; cuesta unos céntimos.
- Motivo: el enunciado anuncia que lo siguiente será medir errores, rendimientos y tiempos de respuesta.

## 2. Resumen corto al principio de `entrega.md`

- [x] Añadir 5–6 líneas al principio con el formato del ejemplo de facturas del enunciado: el proceso, el diagrama simple, los modelos, la demora, el coste y las restricciones.
- Motivo: la entrega es mucho más larga que el ejemplo, y quien corrija tiene que ver de un vistazo que está todo.

## 3. Botón «Saltar la historia» en `entrega.html`

- [x] Añadir un enlace discreto en la portada y en el raíl de capítulos que lleve directamente a «Diagramas».
- Motivo: los 7 capítulos son unas 8 pantallas de scroll antes de llegar al contenido. La primera vez impresiona; la segunda vez molesta, sobre todo a quien corrige.

## 4. Versión para imprimir o exportar a PDF · descartado

- **Descartado:** no se hará.
- ~~Añadir estilos de impresión:~~
  - los capítulos como bloques normales;
  - los dos diagramas visibles;
  - todos los paneles de modelos visibles, no solo la pestaña activa;
  - sin canvas.
- Motivo: si hay que entregar un PDF, ahora la historia se imprime mal (escenario fijo, tarjetas atenuadas, pestañas ocultas).

## 5. Supuestos editables en la calculadora de costes

- [x] Añadir controles para tokens por llamada, turnos y conversaciones adaptativas, con el valor actual marcado como «supuesto».
- Motivo: así se ve qué cifras mueven de verdad el coste.

## 6. Pequeños cierres

- [x] Subir también el diagrama A al editor de draw.io; ahora solo tiene enlace el B.
- [x] Poner en el README una captura o un GIF de la página.
- [x] Hacer push (`git push -u origin main`) y activar GitHub Pages: Settings → Pages → `main` / `(root)`. Publicado en https://alber999.github.io/the-bridge-gen-ai-1.3-modelos-flujo-trabajo/entrega.html

## 7. Soporte multiidioma en `entrega.html`

- [x] Añadir un selector de idioma en la cabecera: español o inglés.
- [x] Al cargar la página, usar el idioma preferido del navegador (`navigator.languages`). Si no coincide con ninguno de los dos, usar inglés por defecto.
- [ ] Decidir si `entrega.md` y el README también tendrán versión en inglés.
- Cómo quedó:
  - La elección se guarda en `localStorage` (`idioma`), igual que el tema, y prevalece sobre el idioma del navegador. Cambia también el atributo `lang` del `<html>`.
  - El texto de la plantilla sigue en español; la traducción está en `scripts/traduccion_en.json` y se incrusta en la página al generarla.
  - Los diagramas se generan en los dos idiomas (`diagramas/*.en.svg` y `*.en.drawio`), y las descargas siguen el idioma activo.
  - Las etiquetas del canvas, la calculadora, el Gantt y los números (`3.610` / `3,610`, `1,01 $` / `$1.01`) cambian con el idioma.

## Descartado

- Versión para imprimir o exportar a PDF (punto 4).
- Más rediseño visual. La página ya tiene una identidad clara, y añadir más efectos empieza a restar a un trabajo que se evalúa por el contenido.
