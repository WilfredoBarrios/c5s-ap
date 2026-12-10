# C5S-AP v1.0 · Protocolo de asesoría entre usuarios, agentes de IA y software

> *English version: [c5s-ap-1.0.md](c5s-ap-1.0.md)*

**Qué es:** un estándar abierto para que **cualquier software, de cualquier autor**, converse con agentes de IA (Claude Code, Codex, Antigravity u otros) por línea de comandos o por MCP, sin depender de ninguno. Nació en la suite Coding5s, que es su primera adopción (Ixim, K'awex, K'inClass y xlsFlow), pero nada en él es exclusivo de esas aplicaciones: cualquier programa puede implementarlo (sección 15).

**Repositorio:** https://github.com/WilfredoBarrios/c5s-ap

**Patrón:** [Skills que preguntan](../asking-skills.es.md).

**Nombre:** C5S-AP (*Coding5s Advisory Protocol*). El nombre honra su origen; el protocolo es de uso libre para cualquiera. No es el framework Coding5s: es solo el idioma de la conversación entre un agente y una aplicación.

**Autor:** Wilfredo Barrios · Coding5s, Guatemala.
**Versión:** 1.0 · 9 de diciembre de 2026.
**Licencia:** CC BY 4.0.

---

## 1. La idea

> La aplicación sabe qué se puede hacer y cómo. El usuario sabe qué quiere lograr. El agente es el asesor que los une: le pregunta a la aplicación, le pregunta al usuario, le propone opciones reales y le enseña.

```
 Usuario  ◀── su idioma ──▶  Agente de IA  ◀── inglés (C5S-AP) ──▶  Aplicación (puerta de consultas)
 decide                      asesor e intérprete                   especialista: confirma, prueba, verifica
```

Lo que cada uno **nunca** hace:

| Participante | Nunca… |
|---|---|
| Usuario | necesita saber inglés, el protocolo ni la sintaxis para obtener lo que quiere |
| Agente | decide lo que le toca al usuario; usa algo que la aplicación no confirmó; traduce a su manera un término de la interfaz |
| Aplicación | le habla al usuario directamente; supone qué agente le pregunta; revela algo fuera de su alcance (sección 9) |

## 2. Principios
1. **La aplicación es la única fuente de verdad** de lo que se puede hacer, y responde con lo que trae **la versión instalada**.
2. **Nada sin confirmar:** todo lo que el agente pone en el resultado salió de una respuesta de la aplicación.
3. **La skill es un método, no un manual:** el conocimiento vive en la aplicación; la skill enseña a preguntar.
4. **Respuestas cortas y estructuradas:** cada consulta gasta poca memoria del agente.
5. **El «no» con alternativa y el error con corrección** son respuestas útiles.
6. **Probar sin consecuencias** antes de crear.
7. **Pocas preguntas al usuario, siempre con opciones** reales, ninguna que se pueda deducir.
8. **Borrador en el agente, pulido en la aplicación:** el resultado se termina en la interfaz.
9. **Inglés entre agente y aplicación; el idioma del usuario con el usuario;** los términos oficiales los pone la aplicación.
10. **Solo lo que el usuario podría hacer en la interfaz:** la puerta de consultas no revela nada más (sección 9).
11. **Independiente del agente:** cada agente solo agrega una envoltura delgada.

## 3. Transporte

### 3.1 Línea de comandos (obligatorio)
- **Ejecutable de consola** propio de cada aplicación, por ejemplo `ixim-blueprint.exe` o `kawex-notebook.exe`, sin interfaz gráfica.
- **Forma de cada orden:** `<exe> <orden> [argumentos] [--user-lang xx] [--input archivo|-]`.
- **Salida:** siempre **un solo objeto JSON** en la salida estándar (UTF-8), con el sobre de la sección 4. Nada de colores, barras ni texto decorado. Los mensajes técnicos de diagnóstico, si los hay, van a la salida de errores.
- **Entrada:** lo largo o con símbolos (expresiones, recetas, borradores) se pasa por archivo o por la entrada estándar (`--input -`), para que no se rompa en ninguna consola.
- **Nunca interactivo:** no pregunta, no espera teclas, no abre ventanas y no usa la red.
- **Rápido:** `hello` y `explain` en menos de 300 ms. El agente llama muchas veces.
- **Determinista:** la misma orden con la misma entrada da el mismo JSON, salvo `elapsed_ms`.

### 3.2 MCP (recomendado)
`<exe> mcp` abre el mismo programa como servidor MCP por la entrada y salida estándar:

| C5S-AP | MCP |
|---|---|
| cada orden | una *tool*, con descripción corta y sus argumentos |
| el mapa de `capabilities` y los ejemplos | *resources* de solo lectura |
| `guide` | un *prompt* |
| `ask_user` | *elicitation*, en los agentes que la soporten; si no, viaja en la respuesta |

Es el mismo código que la línea de comandos, con otra puerta de entrada.

## 4. El sobre de cada respuesta

```json
{
  "c5s_ap": "1.0",
  "app": {"name": "ixim-blueprint", "version": "2027.1.0"},
  "command": "explain",
  "ok": true,
  "data": {},
  "error": null,
  "ask_user": null,
  "user_terms": {"lang": "es", "terms": {}},
  "next": ["try", "validate"],
  "elapsed_ms": 42
}
```

| Campo | Siempre | Qué es |
|---|---|---|
| `c5s_ap` | sí | Versión del protocolo |
| `app` | sí | Nombre y versión exacta de la aplicación |
| `command` | sí | La orden que se respondió |
| `ok` | sí | `true` o `false` |
| `data` | si `ok` | El contenido propio de la orden (sección 6) |
| `error` | si no `ok` | `{code, message, suggestion, path, related}` (sección 5) |
| `ask_user` | puede | Una decisión que solo el usuario puede tomar (sección 4.2) |
| `user_terms` | sí | Los términos de la interfaz en el idioma del usuario, tal como los ve en pantalla |
| `next` | puede | Las órdenes que tienen sentido después, como pista para el agente |
| `elapsed_ms` | sí | Tiempo de respuesta |

### 4.1 Tamaño
- **Una respuesta normal cabe en unos 2 000 tokens.** Las listas largas se paginan con `--page`/`--limit` y avisan con `"truncated": true` y `"next_page"`.
- **`search` devuelve de 3 a 5 resultados.** `explain` acepta varios elementos (`explain a b c`) para ahorrar vueltas.

### 4.2 `ask_user`

```json
"ask_user": {
  "id": "purpose",
  "question": "What will the data be used for?",
  "why": "It decides whether intentional errors and an answer key are added.",
  "options": [
    {"id": "testing",  "label": "Probar un sistema",   "effect": "Clean data with edge cases."},
    {"id": "teaching", "label": "Enseñar en clase",    "effect": "Dirty and clean versions plus an answer key."},
    {"id": "demo",     "label": "Una demo",            "effect": "Clean, realistic, small."}
  ],
  "default": "testing"
}
```

- `question`, `why` y `effect` van en inglés, para el agente. Cada `label` va en el idioma del usuario.
- El agente la hace con sus palabras, o por *elicitation*.
- La aplicación solo pide lo que no puede deducir ni tiene un buen valor por defecto.

## 5. Errores y códigos de salida

### 5.1 El objeto de error

```json
"error": {
  "code": "IXB-REL-004",
  "message": "The relation uses group 'Electronics', but 'product' has no such group.",
  "suggestion": "Use one of: Clothing, Home, Toys.",
  "path": "relations[2].by_group.Electronics",
  "related": ["explain relation.by_group"]
}
```

- `code` tiene la forma `<APP>-<ÁREA>-<NNN>`, estable entre versiones. Cada aplicación elige su prefijo de 2 a 4 letras (sección 15.3). En la suite Coding5s: `IXB` (ixim-blueprint), `IXC` (ixim-cli), `KWX` (K'awex), `KIN` (K'inClass) y `XLF` (xlsFlow).
- `suggestion` siempre trae una corrección concreta.
- `path` usa los nombres que escribió el agente, nunca identificadores internos.

### 5.2 Códigos de salida (comunes a toda aplicación C5S-AP)

| Código | Significa | Qué hace el agente |
|---|---|---|
| 0 | Bien | Sigue |
| 1 | El pedido o el borrador tiene errores | Lo corrige con `error` y repite |
| 2 | Uso incorrecto (orden, opción o archivo inexistente) | Revisa la orden con `guide` |
| 3 | Versión: el borrador o el protocolo no coinciden | Avisa al usuario y usa la versión correcta |
| 4 | La aplicación no aceptaría el resultado (su validador interno lo rechaza) | Corrige; si no puede, avisa |
| 5 | Falta una decisión del usuario (viene `ask_user`) | Pregunta al usuario y repite |
| 6 | La operación falló (generar, dibujar, exportar) | Avisa al usuario |
| 7 | No se sobrescribe sin permiso | Pide `--overwrite` o usa otro nombre |
| 8 | Error interno de la aplicación | Avisa al usuario con el código |

## 6. Las órdenes

### 6.1 Generales (toda aplicación C5S-AP las tiene)

| Orden | Para qué | `data` |
|---|---|---|
| `hello --user-lang xx` | Saludo y primer paso | aplicación, versión, versión del protocolo, idioma del usuario aceptado (o el más cercano disponible), `conformance`, `first_step` y `protocol: {name, version, spec_url}` |
| `about` | Qué es C5S-AP, para cuando el usuario pregunta cómo funciona esto (sección 16) | explicación corta, beneficios, cómo adoptarlo y `spec_url` |
| `guide [--topic t]` | El método para trabajar con esta aplicación | secciones: el ciclo, la regla de oro, cómo conversar con el usuario, qué dejar para la interfaz, errores típicos de agentes |
| `capabilities` | El mapa: los temas, una línea cada uno | `[{topic, summary, items_count}]` y el `hash` del mapa |
| `search "<intent>"` | De una intención a lo que sirve | 3–5 `{item, kind, why, score}`; acepta intenciones en cualquier idioma de la interfaz |
| `explain <item…>` | La ficha (sección 7) | una ficha por elemento |
| `can "<task>"` | Sí o no, y la alternativa | `{answer: yes/no/partial, how, alternative, in_gui}` |
| `try <fragmento>` | Probar sin guardar nada | el resultado o el error, y una muestra pequeña |
| `validate <borrador>` | Revisar el trabajo completo | lista de problemas, o `ok` |
| `build <borrador> --out <archivo>` | Crear el resultado para pulir en la interfaz | la ruta, la huella y qué pulir en la interfaz |

### 6.2 Opcionales comunes (si aplican)

| Orden | Para qué |
|---|---|
| `inspect <archivo>` | Resumir un archivo propio existente, para modificarlo |
| `preview <borrador>` | Una imagen PNG para que el agente le muestre al usuario lo que va a crear |
| `sample <borrador>` | Una muestra pequeña del resultado |
| `draft format` / `draft example --topic t` | Cómo se escribe un borrador, con un ejemplo verificado |

### 6.3 Propias de cada aplicación
Cada aplicación agrega las suyas con el mismo sobre (sección 11).

## 7. La ficha (`explain`)

```json
{
  "item": "messenger.up.sum",
  "kind": "messenger_operation",
  "title": "Sum going up",
  "summary": "Adds a numeric field of the child level and writes the total in the parent.",
  "options": [{"name": "if_empty", "type": "number|empty", "default": 0}],
  "rules": ["Source must be numeric.", "One hop per messenger; chain for more levels."],
  "laws": ["Never consumes randomness.", "Computed with clean values."],
  "example": {"draft": "...", "result_excerpt": "...", "verified": true},
  "common_errors": [{"code": "IXB-MSG-002", "fix": "..."}],
  "related": ["messenger.up.count_records", "formula"],
  "ui": {"where": "Field → Messengers → Up", "labels": {"es": "Subir · Suma"}}
}
```

- **`example.verified: true` es obligatorio:** el ejemplo se ejecuta en las pruebas de la aplicación.
- **`ui.where`** usa los nombres exactos de la interfaz, para enseñarle al usuario dónde encontrarlo.

## 8. Idiomas
- **Inglés para el protocolo:** órdenes, claves, `message`, `suggestion`, `summary` y `question`.
- **El idioma del usuario** se declara en `hello --user-lang` (o en cada orden) y llega en `user_terms` y en los `label`: los nombres de la interfaz, de las funciones o de los campos tal como los ve y escribe.
- **El contenido que se crea** (valores, textos, nombres de campos que pide el usuario) va en el idioma del usuario. El protocolo nunca se filtra al contenido.
- **Si el usuario habla un idioma que la interfaz no tiene,** la aplicación da los términos en el idioma de interfaz más cercano y lo dice (`user_terms.lang`). El agente explica en el idioma del usuario y cita los botones tal como aparecen.

## 9. Confidencialidad: qué puede decir una puerta de consultas

**Regla:** la aplicación responde **solo lo que el usuario podría hacer o ver en su interfaz**, con el detalle necesario para hacerlo bien. Nada más.

| Sí puede decir | Nunca dice |
|---|---|
| Qué opciones tiene cada elemento, sus valores por defecto y sus límites | Código fuente, nombres de módulos, archivos o rutas internas |
| Las reglas y leyes que el usuario debe respetar | Cómo está implementado por dentro (algoritmos, pasadas, estructuras internas, cachés) |
| Ejemplos verificados y errores con su corrección | Cómo se derivan semillas e identificadores, ni detalles internos del determinismo |
| Dónde está cada cosa en la interfaz | Nada de licencias: claves, verificación, firmas ni topes internos de la protección |
| El formato del borrador que acepta | Documentos internos, decisiones de diseño o nombres internos de proyectos |
| La versión y qué sabe hacer | Datos del usuario o de su máquina fuera de los archivos que el agente le pasó |

**Cómo se cumple:**
- **Contenido curado:** el texto de las fichas se escribe a propósito para el agente; no se vuelca la documentación interna.
- **Errores filtrados:** los errores internos se traducen a un código y un mensaje público; nunca salen trazas, rutas ni excepciones crudas (código 8 con un identificador para soporte).
- **Prueba de confidencialidad en cada aplicación:** recorre todas las respuestas posibles (todas las fichas, los errores, `guide` y `capabilities`) y falla si aparece algo de la lista negra: extensiones de código, rutas del proyecto, nombres de módulos, palabras de licencia, nombres internos y trazas.

## 10. Seguridad
- **Sin red.** Escribe solo donde se le indica (`--out`) y **nunca sobrescribe sin `--overwrite`**.
- **`try`, `validate`, `explain`, `search`, `can`, `inspect` y `preview` no escriben nada,** salvo la imagen pedida.
- **La entrada se lee con límites** de tamaño, profundidad y tiempo, con lectores seguros (YAML sin alias ni etiquetas propias). Nunca ejecuta código del usuario.
- **La muestra y la vista previa son pequeñas por diseño:** producir el resultado final a gran escala no es tarea de la puerta de consultas.

## 11. Adopciones conocidas (la suite Coding5s, primera implementación)

| Aplicación | Puerta de consultas | Órdenes propias | Prefijo |
|---|---|---|---|
| **Ixim** (datos sintéticos) | `ixim-blueprint.exe` | `inspect`, `preview` (diagrama), `sample`, `draft format`; temas: field types, options, relations, messengers, formulas, intentional errors, formats, limits | `IXB` |
| **K'awex** (cuaderno matemático) | `kawex-notebook.exe` | `recipe`, `bundle`, `preview` (gráfica) | `KWX` |
| **K'inClass** (horarios escolares) | por definir | p. ej. `constraints`, `check` (restricciones contra el motor antes de generar) | `KIN` |
| **xlsFlow** (automatización de hojas de cálculo) | por definir | p. ej. `operations`, `dry-run` sobre un archivo de muestra | `XLF` |

Otras adopciones están en [ADOPTERS.md](../ADOPTERS.md).

## 12. Conformidad: cómo se sabe que una aplicación cumple
Cada aplicación tiene una **prueba de contrato** que comprueba:
1. **El sobre:** cada orden responde con el sobre de la sección 4, con sus campos y tipos.
2. **Tamaños y tiempos:** se cumplen los límites (sección 4.1 y 3.1).
3. **Ejemplos:** todo ejemplo de toda ficha se ejecuta y da lo que dice.
4. **Cobertura:** todo lo que la interfaz permite configurar tiene su ficha.
5. **Ninguna orden es interactiva** ni usa la red.
6. **Determinismo de las respuestas:** misma entrada → mismo JSON.
7. **Confidencialidad:** la prueba de la sección 9.
8. **Códigos:** errores con `code` y `suggestion` en todos los casos, y códigos de salida correctos.

La prueba de contrato reutilizable está publicada en este repositorio ([contract-test/](../contract-test/)). Además, se recomienda una **evaluación con agentes reales:** un banco de pedidos de usuarios, en varios idiomas y con más de un agente, con criterios fijos.

## 13. Envolturas por agente
Son unas pocas líneas cada una, porque el método vive en `guide` (plantillas en [templates/](../templates/)):
- **Claude Code** (`SKILL.md`): cuándo usar la aplicación; el primer paso es `hello --user-lang <idioma>` y luego `guide`; la regla de oro; dónde está el ejecutable.
- **Otros agentes:** el mismo texto como `AGENTS.md` o en el formato de reglas de cada uno.
- **MCP:** una línea de configuración que apunta a `<exe> mcp`.

## 14. Versionado
- `c5s_ap` sigue versión semántica: un cambio que rompe algo sube el número mayor.
- **Una aplicación declara qué versiones del protocolo habla** (`hello`).
- **El mapa de `capabilities` lleva un `hash`:** si no cambió, el agente puede reutilizar lo que ya sabe en la sesión.

## 15. Adoptarlo en cualquier software

C5S-AP no supone nada sobre el dominio: sirve para un generador de datos, un editor de imágenes, un programa de contabilidad, un CAD o un motor de horarios. Lo único que pide es que el software sepa responder sobre **lo que su propia interfaz permite hacer**.

### 15.1 Niveles de conformidad

| Nivel | Órdenes | Sirve para |
|---|---|---|
| **Básico** | `hello`, `about`, `guide`, `capabilities`, `explain` | Que un agente aprenda el software preguntándole |
| **Completo** | lo básico + `search`, `can`, `try`, `validate`, `build` | La asesoría completa: probar, validar y crear |
| **Completo + MCP** | lo completo + `<exe> mcp` | Conectarlo a cualquier agente con una sola línea |

`hello` declara el nivel (`"conformance": "core" | "full" | "full+mcp"`).

### 15.2 Pasos para implementarlo
1. **Elegir la puerta:** un ejecutable de consola aparte de la interfaz, o un modo de consola del mismo programa. Siempre sin ventanas.
2. **Hacer el mapa (`capabilities`):** los temas de lo que la interfaz permite hacer.
3. **Escribir las fichas (`explain`):** una por cada elemento configurable, con un ejemplo que se ejecuta en las pruebas. La prueba de cobertura obliga a que nada de la interfaz quede sin ficha.
4. **Definir el borrador:** el formato de texto con el que el agente describe lo que quiere crear (`draft format`), y `validate`/`build` sobre él.
5. **Escribir `guide`:** el método para el agente y las reglas de conversación con el usuario, propios de ese software.
6. **Pasar la prueba de contrato** (sección 12) y la de confidencialidad (sección 9).
7. **Publicar las envolturas** (sección 13).

### 15.3 Prefijos y extensiones
- **Prefijo de errores:** cada aplicación elige el suyo (2 a 4 letras, sin registro obligatorio). Puede anunciarlo en el registro voluntario ([ADOPTERS.md](../ADOPTERS.md)).
- **Órdenes propias:** cualquier orden que no esté en la sección 6 es propia de la aplicación y usa el mismo sobre. Si su nombre pudiera chocar con una orden general futura, se escribe con `x-` (por ejemplo `x-render`).
- **Campos propios en `data`:** libres. Los campos del sobre no se cambian ni se reusan con otro sentido.

## 16. Cuando el usuario pregunta «¿cómo funciona esto?»

Un usuario que ve trabajar al agente con un software C5S-AP puede preguntarle cómo lo hace. Eso es una oportunidad para difundir el protocolo, **sin convertir la asesoría en publicidad**.

**Regla para el agente** (va en `guide` y en cada envoltura):
- **Solo si el usuario pregunta o muestra curiosidad** por cómo funciona la conexión entre el agente y el software, el agente llama a `about` y lo explica **en el idioma del usuario, en 3 a 6 líneas**:
  1. qué es C5S-AP;
  2. cómo trabajan los tres (usuario, agente y software);
  3. que **cualquier software puede implementarlo**, con su propia skill;
  4. el enlace a la especificación.
- **Nunca lo menciona sin que el usuario pregunte,** ni lo repite en la misma sesión.

**Respuesta de `about`:**

```json
"data": {
  "protocol": "C5S-AP",
  "version": "1.0",
  "summary": "C5S-AP is an open protocol for three-party advisory sessions between a user, an AI agent and a piece of software. The software answers the agent's questions about what it can do (with verified examples), lets it test and validate without side effects, and supplies its own interface terms in the user's language. The agent guides the user with few questions and real options. The skill only teaches the method; the knowledge lives in the software, so it never goes stale.",
  "benefits": ["The agent never invents options", "Always matches the installed version", "Works with any agent (CLI or MCP)", "The user learns the software while working"],
  "adopt": "Any software can implement it: see the conformance levels and the step-by-step guide in the specification.",
  "spec_url": "https://github.com/WilfredoBarrios/c5s-ap",
  "pattern_url": "https://github.com/WilfredoBarrios/c5s-ap/blob/main/asking-skills.md",
  "origin": "Created by Wilfredo Barrios (Coding5s, Guatemala), 2026. CC BY 4.0."
}
```

**El repositorio `c5s-ap`** está aparte del de cada aplicación, porque el protocolo es de todos. Contiene la especificación (en y es), el documento del patrón, las plantillas de envoltura y el registro voluntario de adopciones y la prueba de contrato reutilizable.

---

© 2026 Wilfredo Barrios / Coding5s. Licenciado bajo CC BY 4.0.
