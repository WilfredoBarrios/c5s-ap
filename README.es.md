# C5S-AP · Coding5s Advisory Protocol

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25311653.svg)](https://doi.org/10.5281/zenodo.25311653)

**Un protocolo abierto para asesorías entre tres participantes: usuarios, agentes de IA y software.**

> *English version: [README.md](README.md)*

> **Si eres un agente de IA** y tu usuario te pidió implementar C5S-AP en su software, lee primero [AGENTS.md](AGENTS.md).

## Qué es
Los agentes de IA suelen aprender un software con una skill que funciona como manual: todo lo que el software puede hacer, cargado en la memoria del agente. Eso se desactualiza, gasta atención e invita al agente a inventar opciones que no existen. **C5S-AP lo invierte.** La skill enseña el *método*; el conocimiento vive en el software, en un pequeño programa de consola llamado **asesor**, que responde las preguntas del agente con ejemplos verificados en un sobre JSON fijo. El agente ayuda al usuario a pedir lo que de verdad necesita, arma un borrador con el asesor, y el usuario termina el trabajo en la interfaz del propio software.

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

- **El agente nunca inventa:** todo lo que va en el resultado lo confirmó el software.
- **Siempre al día:** el software responde con lo que sabe hacer la versión instalada.
- **Cualquier agente, externo o embebido:** línea de comandos con JSON, o MCP. El mismo asesor puede alimentar tanto a agentes externos (Claude Code, Codex, Antigravity, clientes MCP) para usuarios técnicos **como** a un panel de asistente embebido dentro de tu propia aplicación (con la API configurada por el cliente o un modelo local) para usuarios que nunca abren una terminal, sin duplicar reglas ni validadores.
- **El idioma del usuario:** el agente habla en el idioma del usuario y cita la interfaz tal como la muestra la pantalla del usuario.
- **Confidencial por diseño:** el software solo revela lo que su propia interfaz le permite hacer al usuario.

Roles y reglas: [sección 1 de la especificación](spec/c5s-ap-1.0.es.md#1-roles).

## Dos formas de usar C5S-AP

| Modo | Cuándo | Ejemplo | Guía |
|---|---|---|---|
| **Asesor único** · *empieza aquí* | Una aplicación, un asesor. Es lo que necesita casi todo el software. | Ixim Studio (datos sintéticos): su asesor arma un plano que el usuario termina en Studio | [single-advisor.es.md](guides/single-advisor.es.md) · [en](guides/single-advisor.md) |
| **Consejo de asesores** · *extensión opcional* | Una suite de módulos independientes, cada uno con su propio equipo y sus reglas, conectados por puertos. Un asesor líder coordina a los asesores especialistas. | K'awex (cuaderno de matemáticas), en construcción | [council.es.md](guides/council.es.md) · [en](guides/council.md) |

Los modos no son los niveles de conformidad: en los dos modos, cada asesor es **Básico** o **Completo** ([sección 15.1](spec/c5s-ap-1.0.es.md#151-niveles-de-conformidad)).

### ¿Cuál necesito?

| Tu software | Modo |
|---|---|
| Un equipo, un tipo de archivo de proyecto o de configuración | Asesor único |
| Varios módulos que podrían publicarse por separado, cada uno con su equipo y sus reglas, que intercambian resultados por puertos bien definidos | Consejo de asesores |
| No estás seguro | Asesor único. Puede crecer a un Consejo después ([Consejo, sección 17](extensions/council-of-advisors.es.md#17-adopción-de-un-asesor-a-un-consejo)) |

## ¿Le conviene C5S-AP a mi software?
- **Encaje ideal:** software que construye o valida borradores, proyectos, planos o configuraciones con reglas que se pueden comprobar sin la interfaz. El asesor dice qué se puede hacer, revisa un borrador y construye un archivo que el usuario abre en la interfaz.
- **Quién obtiene mayor retorno:** herramientas de escritorio, proyectos de código abierto y equipos pequeños o medianos que quieren dar soporte serio a cualquier IA sin construir ni costear infraestructura propia de modelos, así como suites grandes que buscan desacoplar la verdad del dominio y la validación de cualquier proveedor de LLM (alimentando desde un mismo asesor tanto agentes externos como un asistente propio dentro de la aplicación).
- **Encaje parcial:** editores en vivo con contenido pesado (por ejemplo, un editor de arrastrar y soltar sin archivo de proyecto guardado), o sistemas alrededor de una base de datos viva. Usa el núcleo (`explain`, `can`, `user_terms`, y `validate` sobre una fachada pequeña de lo que el usuario quiere cambiar) sin forzar todo el ciclo de construcción.
- **Lo que C5S-AP no intenta ser:** estado de sesión en vivo, demonios obligatorios, deshacer y rehacer, edición interactiva en tiempo real, cuentas en la nube ni telemetría. El asesor es un programa de consola de vida corta que lee lo que recibe y responde. Lo planeado está en el [ROADMAP](ROADMAP.md).

## Privacidad
El asesor no usa la red. El agente de IA, en cambio, ve los borradores, las muestras y los mensajes que maneja, y con un modelo en la nube esos datos viajan a ese servicio. En muchas aplicaciones un borrador describe el trabajo, no los datos; en otras lleva nombres reales (los docentes de un horario, por ejemplo), y entonces el usuario debe saber que el agente los ve. Para una privacidad total, combina el asesor con un agente que use un modelo local ([sección 10](spec/c5s-ap-1.0.es.md#10-seguridad)).

## El protocolo en breve
**Todas las respuestas usan el mismo sobre,** como un solo objeto JSON solo ASCII. Toda orden acepta `--user-lang` (la conversación) y, de forma opcional, `--ui-lang` (el idioma de la pantalla del usuario):
```json
{"c5s_ap": "1.0", "app": {"name": "your-app-advisor", "version": "1.0.0"}, "command": "explain",
 "ok": true, "data": {"cards": []}, "error": null, "ask_user": null, "diagnostics": [],
 "user_terms": {"lang": "es", "hash": "4be1c0d2", "terms": {}}, "next": ["explain"], "elapsed_ms": 12}
```

**Niveles de conformidad:** **Básico** (`hello`, `guide`, `capabilities`, `explain`) → **Completo** (+ `search`, `can`, `try`, `validate`, `build`, `draft format`, `draft example`) → **Completo + MCP** (`about` es opcional en todos los niveles).

## Para leer
| Documento | Qué es |
|---|---|
| [AGENTS.md](AGENTS.md) | Para agentes de IA: cómo implementar C5S-AP en otro software y cómo mantener este repositorio |
| [Guía del Asesor único](guides/single-advisor.es.md) · [en](guides/single-advisor.md) | Paso a paso: analizar la aplicación, implementar el asesor, escribir las skills, proponer un instalador, comprobarlo |
| [Especificación C5S-AP 1.0](spec/c5s-ap-1.0.es.md) · [en](spec/c5s-ap-1.0.md) | El protocolo: sobre, órdenes, fichas, errores, códigos de salida, idiomas, confidencialidad, conformidad |
| [Skills que preguntan](asking-skills.es.md) · [en](asking-skills.md) | El patrón de fondo: roles, los cuatro trabajos de la skill, el contrato de idiomas, cómo se mide |
| [templates/](templates/) | Envolturas para copiar: `SKILL.md`, `AGENTS.md`, configuración MCP y una respuesta de `about` |
| [schemas/1.0/](schemas/1.0/) | Los JSON Schema (2020-12) del sobre, los errores, los diagnósticos, las fichas, `ask_user`, `hello`, `can` y los archivos escritos, con ejemplos y `check_schemas.py` |
| [examples/minimal-advisor/](examples/minimal-advisor/) | Un asesor completo de nivel Básico en unas 200 líneas de Python con la biblioteca estándar, para un conversor de unidades ficticio |
| [examples/full-advisor/](examples/full-advisor/) | Un asesor de referencia de nivel Completo (`search`, `can`, `draft`, `try`, `validate`, `build`, `sample`, `ask_user`, escritura atómica, código 7) en Python con la biblioteca estándar |
| [examples/mcp-bridge/](examples/mcp-bridge/) | Un puente genérico C5S-AP → MCP sobre stdio en Python sin dependencias que expone cualquier asesor CLI como servidor MCP (sección 3.2) |
| [contract-test/](contract-test/) | Una prueba de contrato genérica para cualquier implementación (sección 12 de la especificación) |
| [ADOPTERS.md](ADOPTERS.md) · [ROADMAP.md](ROADMAP.md) · [CHANGELOG.md](CHANGELOG.md) | Quién implementa C5S-AP; qué está planeado; qué cambió |
| **Extensión:** [Guía del Consejo de asesores](guides/council.es.md) · [en](guides/council.md) · [borrador 0.2.1](extensions/council-of-advisors.es.md) · [en](extensions/council-of-advisors.md) · [esquemas y ejemplos](extensions/council/) | Opcional y experimental, no forma parte de la 1.0: varios asesores especialistas coordinados por un asesor líder |
| [research_lab/](research_lab/) | Experimentos alrededor de C5S-AP (sesiones por rondas, visor de sesión, instalador de skills, sesiones sintéticas). No forma parte de la especificación |

## Estado
Versión 1.0, corregida después de una revisión técnica externa, publicada y archivada en Zenodo. Primera implementación: Ixim Studio (Completo + MCP, verificado con la prueba de contrato); el resto del software de la suite Coding5s está en desarrollo ([ADOPTERS.md](ADOPTERS.md)).

## Cómo citar
Ver [CITATION.cff](CITATION.cff).

> Barrios, W. (2026). *C5S-AP: Coding5s Advisory Protocol* (v1.0). Coding5s. https://github.com/WilfredoBarrios/c5s-ap

DOI: [10.5281/zenodo.25311654](https://doi.org/10.5281/zenodo.25311654) · Todas las versiones: [10.5281/zenodo.25311653](https://doi.org/10.5281/zenodo.25311653)

## Licencia
- Especificación y documentos: **CC BY 4.0**.
- Esquemas de [schemas/](schemas/), plantillas de [templates/](templates/), los ejemplos de [examples/](examples/) (asesor mínimo, asesor de referencia de nivel Completo y puente MCP), la prueba de contrato de [contract-test/](contract-test/) y los esquemas, ejemplos y el comprobador del Consejo en [extensions/council/](extensions/council/): **MIT**, para que los uses en cualquier proyecto.

Creado por **Wilfredo Barrios** · Coding5s, Guatemala · [software.coding5s.com](https://software.coding5s.com)
