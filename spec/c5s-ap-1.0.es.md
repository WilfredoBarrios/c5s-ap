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

## 1. Roles

> **El usuario decide, el intérprete propone y el asesor confirma.**

- **Usuario:** la persona. Decide qué quiere y toma las decisiones que le tocan.
- **Intérprete:** el agente de IA (Claude Code, Codex, Antigravity u otro). Conversa con el usuario en su idioma y con el asesor en el idioma del protocolo.
- **Asesor:** el binario de consola de la aplicación (en Ixim: `ixim-blueprint.exe`). Sabe todo lo que la aplicación permite hacer: responde, enseña, valida, corrige y construye el borrador y una muestra pequeña.
- **Interfaz:** la aplicación con ventanas (en Ixim: Ixim Studio). Ahí el usuario revisa, pule y produce el resultado final.
- **Ejecutor** (opcional): produce el resultado final en volumen, sin ventanas (en Ixim, en el futuro: `ixim-cli`).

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

| Entidad | Hace | Nunca |
|---|---|---|
| Usuario | Dice qué necesita, decide, pule y produce en la interfaz | Necesita saber el protocolo, inglés o la sintaxis |
| Intérprete | Pregunta, traduce, propone, escribe el borrador, reporta | Decide por el usuario; usa algo que el asesor no confirmó; inventa nombres de la interfaz |
| Asesor | Enseña, responde, valida, corrige, construye borrador y muestra | Habla con el usuario; revela algo fuera de lo que la interfaz permite (sección 9); produce el resultado final |
| Interfaz | Abre el borrador, permite pulirlo y produce el resultado final | — |
| Ejecutor (opcional) | Produce el resultado final en volumen | — |

**Reglas de relación:**
1. El usuario **nunca** habla con el asesor, y el asesor **nunca** le habla al usuario. Entre los dos siempre está el intérprete.
2. El usuario sí trabaja con la interfaz (y con el ejecutor, si existe): ahí recibe y termina el resultado.
3. **El usuario decide, el intérprete propone y el asesor confirma.** Cuando una decisión es del usuario, el asesor la marca con `ask_user` y sus opciones reales, y el intérprete se la pregunta.
4. **Nada sin confirmar:** todo lo que el intérprete pone en el resultado o le reporta al usuario salió de una respuesta del asesor.
5. **El asesor enseña su propio idioma:** la skill (o envoltura) solo le dice al intérprete que el asesor existe, dónde está, que empiece con `hello` y `guide`, y la regla de oro. El método, el vocabulario, el formato del borrador y los ejemplos los enseña el asesor.
6. **Las palabras de la interfaz las pone el asesor** (`user_terms`): el intérprete traduce ideas, no nombres de la interfaz.
7. **El asesor señala; no cambia la intención en silencio.** Un error técnico vuelve con `suggestion` y el intérprete corrige el borrador. Lo que cambie lo que el usuario pidió sube al usuario como pregunta.
8. **El asesor no tiene memoria:** cada consulta es independiente y determinista. La conversación la recuerda el intérprete; el trabajo vive en el **borrador**.
9. **El resultado final sale de la interfaz o del ejecutor**, nunca del asesor. El asesor entrega el borrador listo para abrir y una muestra pequeña que lo prueba.

### 1.1 Cómo transcurre una sesión

**La skill solo presenta al asesor.** Le dice al intérprete que el asesor existe, dónde está, que empiece con `hello` y `guide`, y que nunca use nada que el asesor no haya confirmado. Todo lo demás el intérprete lo aprende del asesor durante la sesión.

**Tres capas:**

| Capa | Qué es | Quién la define |
|---|---|---|
| El sobre | La forma fija de cada respuesta: `ok`, `data`, `error`, `ask_user`, `user_terms`, `next` | El protocolo (igual en todo software) |
| El borrador | El documento estructurado donde el intérprete describe lo que quiere crear. El intérprete no da órdenes en texto libre | Cada asesor, que lo enseña con `draft format` y `draft example` |
| La lengua | Inglés entre intérprete y asesor; el idioma del usuario entre usuario e intérprete | El protocolo |

**Siete momentos:**
1. **Presentarse** (`hello`): el asesor dice quién es, su versión, la versión del protocolo y su nivel.
2. **Aprender el método** (`guide`): el asesor le enseña al intérprete los pasos y cómo conversar con el usuario.
3. **Consultar** (`capabilities`, `search`, `explain`, `can`): el mapa; las palabras del usuario convertidas en términos del asesor; fichas con ejemplos comprobados; «¿se puede?», siempre con alternativa.
4. **Probar sin consecuencias** (`try`): ensayar una parte sin escribir nada.
5. **Validar** (`validate`): cada problema vuelve con código, mensaje, sugerencia y lugar (`path`). El intérprete corrige el borrador y vuelve a validar. Así corrige el asesor: señala y sugiere; no cambia nada por su cuenta.
6. **Detenerse cuando la decisión es del usuario** (`ask_user`): el asesor da las opciones reales y el intérprete se las pregunta al usuario.
7. **Construir y probar** (`build`, `sample`): el asesor entrega el borrador listo para abrir en la interfaz, una muestra pequeña y su reporte. El intérprete reporta al usuario en su idioma, con los nombres de `user_terms`.

- En cada respuesta, `next` le sugiere al intérprete el siguiente paso: el asesor guía la sesión.
- Con el nivel Básico solo existen los momentos 1 a 3 (con `capabilities` y `explain`); los momentos 4 a 7 son del nivel Completo.

```mermaid
sequenceDiagram
  participant U as Usuario
  participant I as Intérprete
  participant A as Asesor
  U->>I: lo que necesita (en su idioma)
  I->>A: hello, guide
  A-->>I: versión, método, reglas
  I->>A: search / explain / can
  A-->>I: términos, ejemplos verificados, sí o no con alternativa
  I->>A: validate (borrador)
  A-->>I: error + suggestion
  I->>A: validate (borrador corregido)
  A-->>I: ask_user (opciones reales)
  I->>U: una pregunta, con opciones
  U->>I: decisión
  I->>A: build, sample
  A-->>I: archivo del borrador + muestra + informe
  I->>U: informe (en su idioma, con los términos de la interfaz)
  Note over U: abre el borrador en la Interfaz para pulirlo y producir el resultado final
```

## 2. Principios
1. **El asesor es la única fuente de verdad** de lo que la aplicación puede hacer, y responde con lo que trae **la versión instalada**.
2. **Nada sin confirmar:** todo lo que el intérprete pone en el resultado salió de una respuesta del asesor.
3. **La skill es un método, no un manual:** el conocimiento vive en el asesor; la skill enseña a preguntar.
4. **Respuestas cortas y estructuradas:** cada consulta gasta poca memoria del agente.
5. **El «no» con alternativa y el error con corrección** son respuestas útiles.
6. **Probar sin consecuencias** antes de crear.
7. **Pocas preguntas al usuario, siempre con opciones** reales, ninguna que se pueda deducir.
8. **Borrador con el asesor, pulido en la interfaz:** el resultado final sale de la interfaz o del ejecutor.
9. **Inglés entre intérprete y asesor; el idioma del usuario con el usuario;** los términos oficiales los pone el asesor.
10. **Solo lo que el usuario podría hacer en la interfaz:** el asesor no revela nada más (sección 9).
11. **Independiente del agente:** cada agente solo agrega una envoltura delgada.

## 3. Transporte

### 3.1 Línea de comandos (obligatorio)
- **El asesor:** un ejecutable de consola propio de cada aplicación, por ejemplo `ixim-blueprint.exe` o `kawex-notebook.exe`, sin interfaz gráfica.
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

## 9. Confidencialidad: qué puede decir un asesor

**Regla:** el asesor responde **solo lo que el usuario podría hacer o ver en su interfaz**, con el detalle necesario para hacerlo bien. Nada más.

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
- **La muestra y la vista previa son pequeñas por diseño:** producir el resultado final a gran escala es tarea de la interfaz o del ejecutor, no del asesor.

## 11. Adopciones conocidas (la suite Coding5s, primera implementación)

| Aplicación | Asesor | Órdenes propias | Prefijo |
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
1. **Elegir el asesor:** un ejecutable de consola aparte de la interfaz, o un modo de consola del mismo programa. Siempre sin ventanas.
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

**Regla para el intérprete** (va en `guide` y en cada envoltura):
- **Solo si el usuario pregunta o muestra curiosidad** por cómo funciona la conexión entre el intérprete y el software, el intérprete llama a `about` y lo explica **en el idioma del usuario, en 3 a 6 líneas**:
  1. qué es C5S-AP;
  2. cómo trabajan juntos (usuario, intérprete, asesor e interfaz);
  3. que **cualquier software puede implementarlo**, con su propia skill;
  4. el enlace a la especificación.
- **Nunca lo menciona sin que el usuario pregunte,** ni lo repite en la misma sesión.

**Respuesta de `about`:**

```json
"data": {
  "protocol": "C5S-AP",
  "version": "1.0",
  "summary": "C5S-AP is an open protocol for advisory sessions between a user, an interpreter (the AI agent) and an advisor (the software's console binary). The advisor answers the interpreter's questions about what the software can do (with verified examples), lets it test and validate without side effects, and supplies the interface terms in the user's language. The interpreter guides the user with few questions and real options; the user polishes and produces the final result in the software's interface. The skill only teaches the method; the knowledge lives in the advisor, so it never goes stale.",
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
