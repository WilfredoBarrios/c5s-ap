# C5S-AP · Coding5s Advisory Protocol

**Un protocolo abierto para asesorías entre tres participantes: usuarios, agentes de IA y software.**

> *English version: [README.md](README.md)*

Los agentes de IA suelen aprender un software con una skill que funciona como manual: todo lo que el software puede hacer, cargado en la memoria del agente. Eso se desactualiza, gasta atención e invita al agente a inventar opciones que no existen.

**C5S-AP lo invierte.** La skill enseña el *método*; el conocimiento vive en el software, que responde las preguntas del agente con ejemplos verificados. Y el agente no solo habla con el software: ayuda al usuario a pedir lo que de verdad necesita, le muestra opciones reales y le enseña la herramienta mientras trabaja.

```mermaid
flowchart LR
  U["Usuario<br/>decide"] <-- "idioma del usuario" --> I["Intérprete<br/>agente de IA"]
  I <-- "C5S-AP (inglés, JSON)" --> A["Asesor<br/>binario de consola"]
  A -- "borrador + muestra" --> F[("Borrador")]
  F --> UI["Interfaz<br/>aplicación con ventanas"]
  F -.-> R["Ejecutor<br/>opcional"]
  U <--> UI
  U -.-> R
```

Roles y reglas: [sección 1 de la especificación](spec/c5s-ap-1.0.es.md#1-roles).

## Por qué
- **El agente nunca inventa:** todo lo que va en el resultado lo confirmó el software.
- **Siempre al día:** el software responde con lo que sabe hacer la versión instalada.
- **Cualquier agente:** línea de comandos con JSON, o MCP. Cada agente solo necesita una envoltura delgada.
- **El idioma del usuario:** el agente habla en el idioma del usuario y usa los términos exactos de la interfaz que le da el software.
- **Confidencial por diseño:** el software solo revela lo que su propia interfaz le permite hacer al usuario.

## Para leer
| Documento | Qué es |
|---|---|
| [Skills que preguntan](asking-skills.es.md) · [en](asking-skills.md) | El patrón: roles, los cuatro trabajos de la skill, el contrato de idiomas, cómo se mide |
| [Especificación C5S-AP 1.0](spec/c5s-ap-1.0.es.md) · [en](spec/c5s-ap-1.0.md) | El protocolo: sobre, órdenes, fichas, errores, códigos de salida, confidencialidad, conformidad |
| [templates/](templates/) | Envolturas para copiar: `SKILL.md`, `AGENTS.md`, configuración MCP y una respuesta de `about` |
| [schemas/1.0/](schemas/1.0/) | Los JSON Schema (2020-12) del sobre, los errores, los diagnósticos, las fichas, `ask_user`, `hello`, `can` y los archivos escritos, con ejemplos y `check_schemas.py` |
| [examples/minimal-advisor/](examples/minimal-advisor/) | Un asesor completo de nivel Básico en unas 180 líneas de Python con la biblioteca estándar, para un conversor de unidades ficticio |
| [contract-test/](contract-test/) | Una prueba de contrato genérica para cualquier implementación (sección 12 de la especificación) |
| [ADOPTERS.md](ADOPTERS.md) | Quién implementa C5S-AP y sus prefijos de error |
| [Consejo de asesores](extensions/council-of-advisors.es.md) · [en](extensions/council-of-advisors.md) · [esquemas y ejemplos](extensions/council/) | Borrador 0.2, experimental, no forma parte de la 1.0: varios asesores especialistas con un asesor líder |

## El protocolo en breve
**Órdenes generales:** `hello`, `about`, `guide`, `capabilities`, `search`, `explain`, `can`, `try`, `validate`, `build`.

**Todas las respuestas usan el mismo sobre,** como un solo objeto JSON solo ASCII, y toda orden acepta `--user-lang`:
```json
{"c5s_ap": "1.0", "app": {"name": "your-app-advisor", "version": "1.0.0"}, "command": "explain",
 "ok": true, "data": {"cards": []}, "error": null, "ask_user": null, "diagnostics": [],
 "user_terms": {"lang": "es", "hash": "4be1c0d2", "terms": {}}, "next": ["explain"], "elapsed_ms": 12}
```

**Niveles de conformidad:** **Básico** (`hello`, `about`, `guide`, `capabilities`, `explain`) → **Completo** (+ `search`, `can`, `try`, `validate`, `build`, `draft format`, `draft example`) → **Completo + MCP**.

## Impleméntalo en tu software
1. Agrega un asesor: un ejecutable o un modo de consola sin ventanas. Empieza con el [asesor mínimo](examples/minimal-advisor/).
2. Escribe el mapa `capabilities` y una ficha `explain` por cada elemento configurable, cada una con un ejemplo que se ejecuta en tus pruebas.
3. Define un formato de borrador en texto, con `validate` y `build`.
4. Escribe `guide`: el método para los agentes y las reglas de conversación con tus usuarios.
5. Pasa la [prueba de contrato](contract-test/) (valida contra los [esquemas](schemas/1.0/)) y tus comprobaciones de confidencialidad.
6. Publica envolturas delgadas a partir de [templates/](templates/) y agrégate a [ADOPTERS.md](ADOPTERS.md).

Detalles en la [sección 15 de la especificación](spec/c5s-ap-1.0.es.md#15-adoptarlo-en-cualquier-software).

## Estado
Versión 1.0 (diciembre de 2026), corregida después de una revisión técnica externa y antes de su publicación archivada. Primera implementación: la suite Coding5s (Ixim, K'awex, K'inClass y xlsFlow), en desarrollo. Incluye los JSON Schema, un asesor mínimo y una prueba de contrato reutilizable.

## Cómo citar
Ver [CITATION.cff](CITATION.cff).

> Barrios, W. (2026). *C5S-AP: Coding5s Advisory Protocol* (v1.0). Coding5s. https://github.com/WilfredoBarrios/c5s-ap

## Licencia
- Especificación y documentos: **CC BY 4.0**.
- Esquemas de [schemas/](schemas/), plantillas de [templates/](templates/), el asesor mínimo de [examples/](examples/) y la prueba de contrato de [contract-test/](contract-test/): **MIT**, para que los uses en cualquier proyecto.

Creado por **Wilfredo Barrios** · Coding5s, Guatemala · [software.coding5s.com](https://software.coding5s.com)
