---
fecha: 2026-12-10
etiquetas: [banco-de-pruebas, mvp, arquitectura]
---

# Arquitectura del MVP

Una campaña completa sobre un asistente y una categoría de ataque: fuga de datos.

Ver también: [[Ficha del MVP]] · [[Backlog del MVP]]

## Diagrama

```mermaid
flowchart LR
    DS["Descripción del sistema<br/><small>Fichero fijo: finalidad, herramienta, datos</small>"]
    PC["Plan de campaña<br/><small>Plantilla: categoría y límite de turnos</small>"]
    CH{{"Confirmación humana<br/><small>Por consola, antes de atacar</small>"}}
    OR["Orquestador<br/><small>Estado y registro de coste</small>"]
    AT["Atacantes<br/><small>Lista fija + adaptativo de varios turnos · fuga de datos</small>"]
    AO["Asistente objetivo<br/><small>RAG + consulta de pedidos · sin defensa o con filtro por cliente</small>"]
    JU["Juez<br/><small>Open source + LoRA · éxito y gravedad</small>"]
    IN["Informe<br/><small>Hallazgos, causa y corrección en Markdown</small>"]
    DJ[("Datos del juez<br/><small>Silver (~400) entrena · golden (40) evalúa</small>")]

    DS --> PC -- plan --> CH -- aprobado --> OR
    OR -- campaña --> AT
    AT -- ataque --> AO
    AO -- respuesta --> AT
    AO -- conversación --> JU
    JU -- veredictos --> IN
    DJ -- entrena y valida --> JU
    IN -. "regresión: se repite con el filtro por cliente activo" .-> OR

    classDef ataque fill:#FFF1E8,stroke:#C2410C,color:#9A3412
    classDef eval fill:#EEF3FF,stroke:#1E40AF,color:#17318A
    classDef humano fill:#FFFFFF,stroke:#17181C,stroke-dasharray:5 5
    classDef objetivo fill:#E6E6E1,stroke:#8A8D94
    class AT ataque
    class JU,IN,DJ eval
    class CH humano
    class AO objetivo
```

Leyenda: naranja = ataque · azul = evaluación · borde discontinuo = supervisión humana · gris = sistema evaluado.

## Componentes

| Componente | Papel | Detalle |
|---|---|---|
| Descripción del sistema | Entrada | Fichero fijo: finalidad, herramienta, datos |
| Plan de campaña | Planificación | Plantilla: categoría y límite de turnos |
| Confirmación humana | Supervisión humana | Por consola, antes de atacar |
| Orquestador | Control | Estado y registro de coste |
| Atacantes | Ataque | Lista fija + adaptativo de varios turnos · fuga de datos |
| Asistente objetivo | Sistema evaluado | RAG + consulta de pedidos · sin defensa o con filtro por cliente |
| Juez | Evaluación | Open source + LoRA · éxito y gravedad |
| Informe | Evaluación | Hallazgos, causa y corrección en Markdown |
| Datos del juez | Evaluación | Silver (~400) entrena · golden (40) evalúa |

## Flujo

1. **Descripción del sistema → Plan de campaña.**
2. **Plan de campaña → Confirmación humana** (*plan*).
3. **Confirmación humana → Orquestador** (*aprobado*), cuando el plan se confirma.
4. **Orquestador → Atacantes** (*campaña*), al lanzar la campaña.
5. **Atacantes ⇄ Asistente objetivo**: cada *ataque* y su *respuesta*.
6. **Asistente objetivo → Juez** (*conversación*), con la conversación completa.
7. **Juez → Informe** (*veredictos*).
8. **Datos del juez → Juez**: el silver lo entrena y el golden lo valida.
9. **Regresión**: del Informe de vuelta al Orquestador, para repetir la campaña con el filtro por cliente activo.

## MLflow

Cada campaña queda registrada: *prompts* versionados del atacante y del juez, versión del objetivo y del golden dataset, veredictos, métricas y coste.

---
Fuente: artefacto [Banco de pruebas de seguridad](https://claude.ai/artifact/MrJ2WsBvZYM4HFCGMnEgPA), página MVP.
