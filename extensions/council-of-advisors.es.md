# C5S-AP · Consejo de asesores (borrador 0.2.1)

> *English version: [council-of-advisors.md](council-of-advisors.md)*

**Autor:** Wilfredo Barrios · Coding5s, Guatemala. **Licencia:** CC BY 4.0. Esquemas, ejemplos y `check_examples.py` en [council/](council/): MIT.

**Qué es, para quién es y que es opcional.** El Consejo de asesores es una **extensión opcional** de C5S-AP 1.0 para suites cuyo conocimiento no cabe en un solo asesor: varios módulos independientes, cada uno con su propio equipo y sus reglas, que intercambian resultados por puertos tipados (por ejemplo, un cuaderno de matemáticas donde un módulo resuelve ecuaciones y otro dibuja gráficas). Un **asesor líder** dirige las peticiones del agente a **asesores especialistas**, guarda los valores compartidos en un **Almacén** y construye el trabajo completo. Si tu software es una sola aplicación con un solo tipo de archivo de proyecto, no lo necesitas: usa un asesor único ([guía](../guides/single-advisor.es.md)). La guía paso a paso de este modo es [guides/council.es.md](../guides/council.es.md).

## 0. Estado, alcance y lo que no busca

- **Estado:** borrador experimental 0.2.1 (la 0.2 con los arreglos de una revisión externa: sección 5, sección 8 y el CHANGELOG). **No forma parte de C5S-AP 1.0.** Se publica para implementarlo y medirlo; los comentarios van a los *issues* del repositorio.
- **Qué es:** una extensión en la que el conocimiento de una aplicación se reparte entre varios **especialistas**, coordinados por un **asesor líder**. Cada uno es un asesor C5S-AP 1.0.
- **Qué hereda de [C5S-AP 1.0](../spec/c5s-ap-1.0.es.md), sin repetirlo:** los roles (usuario, intérprete, asesor, interfaz, ejecutor), el sobre con `diagnostics` y `error.exit_code`, los códigos de salida, las rutas JSON Pointer, la salida JSON solo en ASCII y la entrada UTF-8 validada, `--user-lang` en cada llamada (también a cada especialista), `user_terms` con `hash`, `ask_user` con `answer`, las reglas de `next`, la regla de extensibilidad, los comandos que escriben (`--out`, `--overwrite`, escritura atómica, `data.written`), el transporte, la confidencialidad y el modelo de amenazas. Este documento solo dice lo que el Consejo agrega o precisa.
- **Lo que 0.2 no busca:** especialistas de terceros, líderes intermedios, especialistas que hablen entre sí, ejecución en paralelo y un modo de proceso persistente (sección 15 y «Fuera de alcance»).

## 1. Terminología y lenguaje normativo

- Las palabras **DEBE**, **NO DEBE**, **DEBERÍA**, **NO DEBERÍA** y **PUEDE** se interpretan como describe BCP 14 ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119), [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174)) cuando, y solo cuando, aparecen en mayúsculas. Equivalen a **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** y **MAY** de la versión en inglés.
- Todo ejemplo es no normativo; si un ejemplo y el texto no coinciden, manda el texto. Cada bloque JSON de este documento es igual a un archivo de [council/examples/](council/examples/) o válido contra un esquema de [council/schemas/](council/schemas/); `check_examples.py` lo comprueba.
- **Asesor líder:** el asesor con el que empieza el intérprete; dirige, valida el conjunto y construye.
- **Especialista:** un asesor dueño de una o más secciones y autoridad sobre su contenido.
- **Sección:** una parte con nombre de la receta, con exactamente un especialista dueño.
- **Puerto:** una entrada o salida tipada de una sección (`inputs`, `outputs`).
- **Receta del Consejo:** el único documento que guarda el estado del trabajo (sección 7).
- **Almacén:** los valores compartidos de la receta (sección 8).
- **Directorio:** la lista de especialistas del líder, con sus tarjetas y su disponibilidad (sección 5).
- **Registro local:** el archivo que dice cómo ejecutar cada asesor (sección 4).
- **Sello:** la huella que devuelve un especialista cuando su sección pasa `validate` (sección 9.3).

## 2. Roles, fuentes de verdad y fronteras de confianza

**Fuentes de verdad:** cada especialista es la fuente de verdad de **su dominio**; el líder es la autoridad sobre **la estructura, la compatibilidad y la construcción del conjunto**. El usuario sigue decidiendo; el intérprete sigue proponiendo.

| Parte | Hace | NO DEBE |
|---|---|---|
| **Líder** | Tiene el directorio; define las claves del Almacén; enruta (`data.route`); informa `status`; valida estructura, conjunto y construibilidad; construye y publica | Hacer de intermediario de las conversaciones con especialistas; juzgar el contenido de una sección; reemplazar una sección fallida por un valor por defecto |
| **Especialista** | Responde sobre su área; enseña la forma de sus secciones; valida su contenido y devuelve un sello; construye sus secciones cuando el líder lo pide | Dirigir al intérprete a otro especialista; escribir en el Almacén; hablar con otros especialistas; preguntar algo fuera de su ámbito |
| **Intérprete** | Pide al líder la dirección; habla con cada especialista directamente; escribe la receta y copia los sellos; lleva las decisiones del usuario al Almacén; envía a cada especialista solo su proyección | Ejecutar algo que no esté en el registro local; marcar por sí mismo una sección como validada; unir secciones sin el líder |

**Fronteras de confianza:** la receta, el contenido de las secciones y las respuestas de los especialistas son datos no confiables para el líder (los vuelve a comprobar). El intérprete no confía en ninguna línea de comandos que dé un asesor: solo ejecuta lo que lista el registro local.

## 3. Conformidad

| Perfil | Requiere |
|---|---|
| **Especialista** | Núcleo de C5S-AP 1.0 (`hello`, `about`, `guide`, `capabilities`, `explain`), más `validate` y `try` de sus secciones (secciones 9 y 10), más `build` de sus secciones cuando el líder lo pide (sección 11). Su `hello` lleva `data.council_card` (sección 5) |
| **Líder** | Completo de C5S-AP 1.0, más `status` (sección 11.5), `data.route` en `search` (sección 6) y `data.council` en `hello` (sección 5); `validate` y `build` trabajan sobre la receta entera |

- **Nivel `full+council`:** el líder cumple el perfil Líder y cada especialista de su registro local cumple el perfil Especialista. El `hello` del líder declara `"conformance": "full+council"`; el de un especialista declara `core`, porque su `validate`, `try` y `build` solo cubren sus propias secciones. Esto corrige el borrador 0.1, que pedía a los especialistas «Núcleo con `validate`».
- Un líder **PUEDE** ofrecer también MCP (C5S-AP 1.0, sección 3.2).

## 4. Identidad de los asesores y registro local

- **Un asesor es una unidad lógica, no un archivo.** Cada uno tiene un `advisor_id` opaco. El registro local **PUEDE** apuntar varios `advisor_id` al mismo ejecutable con `--advisor <id>`, o cada uno a su propio ejecutable; esta especificación no exige ninguna de las dos.
- **El registro local** es `council-registry.json`, instalado con la aplicación **en la misma carpeta que el ejecutable del líder**. Lo escribe el instalador; ningún asesor lo dicta. Esquema: [council-registry.schema.json](council/schemas/council-registry.schema.json).

<!-- example: council-registry.json -->
```json
{"council_registry": "1",
 "lead": {"advisor_id": "lead", "exe": "app-advisor.exe", "args": ["--advisor", "lead"]},
 "advisors": [
  {"advisor_id": "symbolic", "exe": "app-advisor.exe", "args": ["--advisor", "symbolic"]},
  {"advisor_id": "plot", "exe": "plot/app-plot.exe", "args": []}]}
```

- **Cómo ejecuta el intérprete un asesor:** busca el `advisor_id` en el registro e inicia `exe` (relativo a la carpeta del registro) con `args` seguidos del comando C5S-AP y sus argumentos, como un vector de argumentos. **NO DEBE** usar un intérprete de órdenes (`cmd`, `sh`, `powershell` o similar), **NO DEBE** agregar argumentos libres y **NO DEBE** ejecutar nada que no esté en el registro.
- Un `advisor_id` que no está en el registro: el intérprete se detiene sin iniciar ningún proceso (`CNC-REG-001`, código de salida 2). Una entrada con ruta absoluta, `..`, un intérprete de órdenes o argumentos inseguros no es válida (`CNC-REG-002`, código de salida 2).
- **Disponibilidad:** el `hello` del líder ejecuta el `hello` de cada especialista del registro. Un especialista que no responde bien queda como `unavailable`, con el aviso `CNC-AVL-001`, y fuera del enrutamiento; la sesión sigue.

## 5. El directorio

- **El `hello` de cada especialista** lleva `data.council_card`: [directory-card.schema.json](council/schemas/directory-card.schema.json).
- **Propiedad, capacidad y dependencia son cosas distintas:**
  - `sections`: las secciones que controla, por nombre, cada una con su propio `schema_version`, `section_schema_hash`, `inputs` y `outputs`. Un especialista **PUEDE** ser dueño de varias secciones; la tarjeta **DEBE** listar al menos una. **La propiedad es exclusiva:** dos especialistas que reclaman la misma sección son un defecto de instalación (`CNC-OWN-002`, código de salida 8).
  - `capabilities`: lo que sabe hacer. Las capacidades **PUEDEN** coincidir entre especialistas.
  - `inputs` y `outputs` de cada sección: los puertos tipados. `inputs` dice lo que esa sección acepta de otras secciones; `outputs`, lo que produce. El tipo de un puerto es un tipo de medio.
- `keywords` y `not_mine` (exclusiones explícitas) ayudan a enrutar. `needs_storehouse` lista las claves del Almacén que usa, cada una con `type` y `meaning`.
- **El esquema de la sección** (un JSON Schema 2020-12 del contenido de la sección) no va en la tarjeta: la tarjeta lleva solo su `section_schema_hash` (`sha256:` y el SHA-256 de su forma RFC 8785) y `schema_version`. El esquema completo lo da el `explain --schema <sección>` del especialista (`directory-card.schema.json#/$defs/section_schema_answer`; ejemplo: [section-schema.chart.json](council/examples/section-schema.chart.json)), y su huella **DEBE** coincidir con la de la tarjeta. Así el `hello` del líder sigue siendo pequeño con muchos especialistas.

<!-- example: directory-card.plot.json -->
```json
{"advisor_id": "plot", "version": "0.2.0", "area": "charts",
 "keywords": ["plot", "chart", "axis", "graph"], "not_mine": ["ode", "notebook layout"],
 "capabilities": ["plot.2d", "plot.scatter"],
 "needs_storehouse": [{"key": "user_lang", "type": "string", "meaning": "language of the user and of labels"}],
 "sections": {"chart": {"schema_version": "1",
  "section_schema_hash": "sha256:6cdffd6defa067a3d541c8c4ebbbc18325098748b76990447bb3ab9181a95a58",
  "inputs": {"series": {"accepts": ["application/vnd.example.series+json"]}},
  "outputs": {"figure": {"type": "image/svg+xml"}}}}}
```

- **El `hello` del líder** lleva `data.council`: el directorio, con `council: "0.2.1"`, cada asesor con `status` (`available` o `unavailable`) y su tarjeta, y `storehouse_keys` (sección 8). Esquema: `directory-card.schema.json#/$defs/directory`; ejemplo: [directory.lead-hello.json](council/examples/directory.lead-hello.json).
- **Lo que revela el directorio:** áreas, palabras clave, exclusiones, capacidades, puertos, claves del Almacén y formas de las secciones. Nunca el interior de un especialista (sus reglas, algoritmos o archivos).

## 6. Enrutamiento: `data.route`

- El `search` del líder devuelve **`data.route`** ([route.schema.json](council/schemas/route.schema.json)). **`next` conserva exactamente su significado de C5S-AP 1.0** (una lista de nombres de comandos).
- `route.status` es uno de:
  - **`matched`:** `steps` es una lista ordenada de uno o más `{advisor_id, command, topic, section}`. Una petición que abarca varios dominios («resuelve esta ecuación y grafícala») da varios pasos, en el orden a seguir.
  - **`ambiguous`:** varios especialistas podrían atender; `candidates` lista al menos dos, con `why`, y `steps` va vacío. El líder **NO DEBE** elegir en silencio. Si la elección es del usuario, la respuesta lleva `ask_user` (código de salida 5, `CNC-ASK-001`); si no, el aviso `CNC-RTE-002`, y el intérprete precisa la petición.
  - **`uncovered`:** ningún especialista atiende; `steps` va vacío, `alternative` es OBLIGATORIO y la respuesta lleva el aviso `CNC-RTE-001`. Es un «no» con alternativa, así que `ok` es `true`.
- El enrutamiento **NO DEBE** usar puntajes. **DEBE** saltarse a los especialistas `unavailable`.

<!-- example: envelope.lead-search.json -->
```json
{"c5s_ap": "1.0", "app": {"name": "example-lead", "version": "0.2.0"}, "command": "search", "ok": true,
 "data": {"route": {"status": "matched",
  "steps": [{"advisor_id": "symbolic", "command": "explain", "topic": "ode.solve", "section": "ode"},
            {"advisor_id": "plot", "command": "explain", "topic": "plot.2d", "section": "chart"}],
  "reason": "The request asks to solve an equation and to plot its solution."}},
 "error": null, "ask_user": null, "diagnostics": [],
 "user_terms": {"lang": "es", "hash": "7c2e91d0", "terms": {}}, "next": ["explain"], "elapsed_ms": 21}
```

Otros ejemplos: [route.ambiguous.json](council/examples/route.ambiguous.json) y [route.uncovered.json](council/examples/route.uncovered.json).

## 7. La receta del Consejo

### 7.1 Identidad y revisión
- La receta es un documento JSON ([council-recipe.schema.json](council/schemas/council-recipe.schema.json)) con `council_recipe: "0.2"`, `recipe_id` (un UUID que identifica el trabajo, creado por el intérprete), `revision` (un entero que el intérprete **DEBE** subir en 1 con cada cambio que escribe), `goal`, `storehouse` y `sections`.

### 7.2 Secciones
- Cada sección es `{advisor_id, status, seal, inputs, content}`. `advisor_id` **DEBE** ser dueño de la sección: el nombre de la sección es una clave de `sections` en su tarjeta (`CNC-OWN-001`, código de salida 1). `content` **DEBE** ser válido contra el esquema de esa sección (sección 5).
- `status` es `draft`, `validated`, `ready`, `stale` o `failed` (sección 9.4). El intérprete lo escribe según las respuestas que recibe; **el líder nunca confía en él** y lo deduce de los sellos.

### 7.3 Puertos
- `inputs` relaciona cada puerto de entrada con `{"from": "<sección>.<puerto>"}`. La sección indicada **DEBE** existir y su dueño **DEBE** declarar ese puerto de salida (`CNC-DEP-002`), y el tipo de la salida **DEBE** estar entre los tipos que la entrada `accepts` (`CNC-DEP-003`). Ambos salen con código 1.

<!-- example: council-recipe.stale.json -->
```json
{"council_recipe": "0.2", "recipe_id": "550e8400-e29b-41d4-a716-446655440000", "revision": 4,
 "goal": "Resolver y graficar y' = -2y con y(0) = 1",
 "storehouse": {
  "user_lang": {"value": "es", "type": "string", "meaning": "language of the user and of labels", "revision": 2, "from": "user", "asked_by": "lead"},
  "seed": {"value": 20261212, "type": "integer", "meaning": "seed of every random choice", "revision": 1, "from": "lead"},
  "precision": {"value": 4, "type": "integer", "meaning": "decimal digits shown in results", "revision": 1, "from": "user", "asked_by": "symbolic"}},
 "sections": {
  "ode": {"advisor_id": "symbolic", "status": "ready",
   "seal": {"hash": "sha256:dde97f72d00742ba2e326748b6c42357fa545c396338404a539510cd07c18e03", "advisor_id": "symbolic",
            "advisor_version": "0.2.0", "schema_version": "1", "storehouse": {"precision": {"revision": 1, "value_hash": "sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"}}, "inputs": {}},
   "inputs": {},
   "content": {"equation": "dy/dx = -2*y", "initial": "y(0) = 1", "range": [0, 5], "points": 51}},
  "chart": {"advisor_id": "plot", "status": "stale",
   "seal": {"hash": "sha256:fdff96883cdb3a4ba19d08381c3c0beeaf9658c01dca539a79dde93fb091652c", "advisor_id": "plot",
            "advisor_version": "0.2.0", "schema_version": "1", "storehouse": {"user_lang": {"revision": 1, "value_hash": "sha256:50eac10e7966a04e139902940a2a8e129a4597574c709cb8d01939ace56ff9c3"}},
            "inputs": {"series": "sha256:dde97f72d00742ba2e326748b6c42357fa545c396338404a539510cd07c18e03"}},
   "inputs": {"series": {"from": "ode.series"}},
   "content": {"plot_type": "2d", "axes": {"x": "t", "y": "y(t)"}, "title": "Decaimiento exponencial"}}}}
```

`chart` está `stale` porque `user_lang` pasó de la revisión 1 a la 2 después de que `plot` la selló.

### 7.4 Proyección
- El intérprete **DEBE** enviar a un especialista solo su **proyección**: el encabezado (`council_recipe`, `recipe_id`, `revision`, `goal`), la sección en la que trabaja, las secciones de las que vienen sus `inputs` y las claves del Almacén de su `needs_storehouse`. La proyección tiene la misma forma que la receta. Ejemplo: [council-recipe.projection-chart.json](council/examples/council-recipe.projection-chart.json).
- **Solo el líder recibe la receta entera,** para validar y construir.

## 8. El Almacén

El Almacén existe solo en el Consejo: guarda los valores que comparten varios especialistas. Con un asesor único no hay Almacén; esos valores viven en el borrador.

- **Claves:** el líder las define en `hello.data.council.storehouse_keys`, cada una con `key`, `type` y `meaning` (y las explica con `explain storehouse`). **El nombre de la clave es el identificador.** El intérprete **NO DEBE** inventar claves (`CNC-STO-001`, código de salida 1).
- **Entradas:** `{value, type, meaning, revision, from, asked_by}` ([storehouse-entry.schema.json](council/schemas/storehouse-entry.schema.json)). `from` es `user` (una decisión del usuario, con `asked_by`: quién la necesitó) o `lead` (un valor común que pone el líder). `value` **DEBE** coincidir con `type` (`CNC-STO-002`, código de salida 1).
- **Claves de los especialistas:** un especialista **NO DEBE** declarar en `needs_storehouse` una clave que el líder no haya definido (`CNC-STO-004`), ni una clave del líder con otro `type` (`CNC-STO-003`); ambos son defectos de instalación (código de salida 8), y el líder lista a ese especialista como `unavailable`. `meaning` es documentación: no se compara.
- **Quién escribe:** solo el intérprete, con las decisiones del usuario y los valores del líder. Los especialistas **NO DEBEN** escribir en él.
- **Cambiar un valor** es una decisión nueva: el intérprete sube su `revision` (y la de la receta), y toda sección que usó la clave queda `stale` por su sello (sección 9). El sello registra además una huella del valor, así que un valor cambiado sin revisión nueva también deja esas secciones `stale`.
- **Construir primero, preguntar después:** el líder **DEBERÍA** llenar él mismo toda clave que tenga un buen valor por defecto (`from: "lead"`; por ejemplo, el idioma del usuario desde `--user-lang`) y listar esos valores en `status.storehouse_defaults`. El usuario puede cambiarlos después, como cualquier otra decisión.
- **Preguntas compartidas en una tanda, solo si hacen falta:** el `status` del líder lista en `storehouse_missing` solo las claves sin un buen valor por defecto, y devuelve un `ask_user` de C5S-AP 1.0 por clave en `questions`. El intérprete **DEBERÍA** hacerlas juntas, en un solo mensaje. Ejemplo: [status.questions.json](council/examples/status.questions.json).
- **Dónde va la respuesta:** `answer: {"via": "draft", "path": "/storehouse/<clave>/value"}`: el valor de la entrada, nunca la entrada completa. Cada opción **PUEDE** llevar además `value`, con el tipo real de la clave (lo permite la regla de extensibilidad de `ask_user`); el intérprete escribe ese `value`. Si una opción no trae `value`, el líder convierte su `id` al `type` de la clave y, si no puede, la rechaza con `CNC-STO-002`.
- **El `ask_user` de un especialista** **DEBE** preguntar solo por claves de su `needs_storehouse` (`answer.path` `/storehouse/<clave>/value`) o por decisiones de sus propias secciones (`/sections/<su sección>/...`). Cualquier otra cosa es un error de protocolo (sección 12): el intérprete no le pregunta al usuario.

## 9. Dependencias y ciclo de vida

### 9.1 Grafo
- Las secciones y sus `inputs` forman un grafo dirigido. Un ciclo es un error antes de construir (`CNC-DEP-001`, código de salida 1).

### 9.2 Orden
- El líder calcula el **orden topológico**; cuando varias secciones están listas a la vez, va primero aquella cuyo nombre va antes en orden de puntos de código. La misma receta da siempre el mismo orden.

### 9.3 El sello de validación
- Cuando el `validate` de un especialista pasa para una sección, devuelve `data.seal` ([seal.schema.json](council/schemas/seal.schema.json)). El intérprete **DEBE** copiarlo, sin cambios, en la sección, y poner su `status` en `validated`.
- **La entrada del sello** es un objeto con exactamente estos miembros:
  - `council_seal`: `"0.2"`;
  - `section`: el nombre de la sección;
  - `advisor_id`, `advisor_version` (la `version` de la tarjeta) y `schema_version`;
  - `content`: el contenido de la sección;
  - `storehouse`: `{clave: {revision, value_hash}}` de cada clave del `needs_storehouse` del especialista presente en el Almacén, donde `value_hash` es `"sha256:"` + el SHA-256 de la forma canónica RFC 8785 del valor;
  - `inputs`: `{puerto: hash}`, el `hash` del sello de la sección de la que viene cada puerto de entrada.
- **`hash`** = `"sha256:"` seguido del SHA-256 en hexadecimal minúsculo de los bytes UTF-8 de la entrada del sello serializada con el JSON Canonicalization Scheme ([RFC 8785](https://www.rfc-editor.org/rfc/rfc8785)). El sello repite además `advisor_id`, `advisor_version`, `schema_version`, `storehouse` e `inputs`.

Entrada del sello de `ode` ([seal-input.ode.json](council/examples/seal-input.ode.json)):

<!-- example: seal-input.ode.json -->
```json
{"council_seal": "0.2", "section": "ode", "advisor_id": "symbolic", "advisor_version": "0.2.0", "schema_version": "1",
 "content": {"equation": "dy/dx = -2*y", "initial": "y(0) = 1", "range": [0, 5], "points": 51},
 "storehouse": {"precision": {"revision": 1, "value_hash": "sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"}}, "inputs": {}}
```

Su forma canónica es `{"advisor_id":"symbolic","advisor_version":"0.2.0","content":{"equation":"dy/dx = -2*y","initial":"y(0) = 1","points":51,"range":[0,5]},"council_seal":"0.2","inputs":{},"schema_version":"1","section":"ode","storehouse":{"precision":{"revision":1,"value_hash":"sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"}}}`, y el sello es:

<!-- example: seal.ode.json -->
```json
{"hash": "sha256:dde97f72d00742ba2e326748b6c42357fa545c396338404a539510cd07c18e03",
 "advisor_id": "symbolic", "advisor_version": "0.2.0", "schema_version": "1",
 "storehouse": {"precision": {"revision": 1, "value_hash": "sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"}}, "inputs": {}}
```

### 9.4 Estados
- El líder, sin memoria, **deduce** el estado de cada sección a partir de la receta, en orden topológico:
  - sin sello: `draft` (o `failed`, si la receta lo dice);
  - el sello recalculado con el contenido actual, las versiones actuales del directorio, las revisiones y valores actuales del Almacén, y los sellos actuales de sus entradas difiere de `seal.hash`, o una de sus entradas está `draft`, `stale` o `failed`: **`stale`**;
  - la receta dice `failed`: `failed`;
  - si no, `validated`, y **`ready`** cuando todas sus entradas están `ready` y pasa los niveles de estructura y conjunto (sección 10).
- `failed` lo escribe el intérprete cuando el `validate` del especialista rechaza la sección, o cuando el nivel construible la señala. El líder **PUEDE** bajar un estado; **NO DEBE** subirlo más allá de lo que prueban los sellos.
- **Cascada:** un cambio en una sección cambia su sello, así que toda sección que la toma como entrada queda `stale`; un cambio en una clave del Almacén hace lo mismo con toda sección que la usó. Nadie tiene que recordar nada.
- **Nada `stale` ni `failed` se construye** (`CNC-SEC-001` y `CNC-SEC-002`, código de salida 1).

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> validated: el validate del especialista pasa (sello)
  draft --> failed: el validate del especialista falla
  validated --> ready: entradas listas, estructura y conjunto pasan
  validated --> stale: cambió contenido, valor del Almacén, sello de entrada o versión
  ready --> stale: cambió contenido, valor del Almacén, sello de entrada o versión
  ready --> failed: el nivel construible señala la sección
  stale --> validated: validada de nuevo (sello nuevo)
  failed --> draft: el intérprete corrige el contenido
  ready --> [*]: construida
```

## 10. Validación en cuatro niveles

| Nivel | Quién | Qué | Errores |
|---|---|---|---|
| **Estructura** | Líder | La receta contra su esquema; cada `content` contra el esquema de su sección (sección 5; un validador JSON Schema estándar, sin conocimiento del dominio); propiedad; puertos; tipos; claves y tipos del Almacén; sin ciclos | `CNC-OWN-*`, `CNC-DEP-*`, `CNC-STO-*`, con `path` |
| **Contenido** | Cada especialista | Su sección está bien según las reglas de su área, aunque la estructura sea válida. Si pasa, el sello | Los códigos propios del especialista, con `path` |
| **Conjunto** | Líder | Los sellos coinciden (sección 9.4); lo que cada sección usa de otra es lo que esa otra produce | `CNC-SEAL-001`, `CNC-SEAL-002` |
| **Construible** | Líder, con los especialistas | Una **construcción de prueba** de la receta entera en una carpeta temporal, por el mismo camino que `build` salvo la publicación (sección 11) | `CNC-BLD-002`, diciendo qué sección, o qué par de secciones, no encaja |

- El `validate` del líder **DEBE** correr los cuatro niveles, en este orden, y **DEBE** detenerse en el primer nivel que falle. Devuelve `ok: true` solo cuando pasan los cuatro, así se mantiene la garantía de C5S-AP 1.0: lo que acepta el `validate` del líder, su `build` lo construye.
- El `validate` y el `try` de un especialista revisan su sección en una proyección: `validate --input <proyección> --section <nombre>` y `try --input <proyección> --section <nombre> --at <JSON Pointer>`.

## 11. Construcción, verificación y publicación

### 11.1 Orden y carpeta temporal
- `build --input <receta> --out <carpeta>` del líder corre primero `validate` (sección 10). Luego pide a cada especialista, **en serie y en orden topológico**, que construya su sección: `build --input <proyección> --section <nombre> --out <tmp>/<sección>/`.
- `<tmp>` es una carpeta temporal; cada implementación decide su nombre y lugar, pero **DEBE** estar **en el mismo volumen que `--out`**. Cada especialista **DEBE** escribir solo dentro de `<tmp>/<sección>/`.

### 11.2 Verificación
- El líder comprueba que existe cada salida declarada y que dos secciones no escribirían el mismo archivo final (`CNC-BLD-001`, código de salida 1): nunca «gana la última». Cuando todo pasa, la construcción queda **`verified`**.

### 11.3 Publicación
- El líder mueve el resultado a `--out` con un cambio de nombre atómico en el mismo volumen, según las reglas de C5S-AP 1.0 para los comandos que escriben. Entonces la construcción queda **`committed`**.
- Si algo falla, el líder borra `<tmp>` y deja `--out` intacta. Si la construcción falla después de que `validate` aceptó la receta, es un defecto de un asesor (`CNC-BLD-003`, código de salida 4).
- **`verified` no es la aprobación del usuario:** significa que pasaron los contratos técnicos. La última palabra es del usuario, en la interfaz.

### 11.4 Informe y correcciones
- `data` del `build` del líder sigue [build-report.schema.json](council/schemas/build-report.schema.json): `build` (`status`, `recipe_id`, `revision`, `fingerprint`), `report` (`order`, `sections_built`, `fixes_applied`, `polish_in_interface`) y `written` (C5S-AP 1.0).
- El líder y los especialistas **PUEDEN** aplicar solo **correcciones técnicas con una única respuesta correcta** (un formato, una referencia rota, un nombre que debe coincidir con un puerto). Elegir un valor, un valor por defecto o un estilo es una decisión: va al usuario, o es un valor por defecto que el especialista declara en su `explain`. **Toda corrección DEBE estar en `fixes_applied`,** como `{section, path, before, after, reason}`.

<!-- example: build-report.committed.json -->
```json
{"build": {"status": "committed", "recipe_id": "550e8400-e29b-41d4-a716-446655440000", "revision": 5,
  "fingerprint": "sha256:25e8448014b9f1737016d4f5b2609848cacae44992fc0bc2bc482dcfc7df580f"},
 "report": {"order": ["ode", "chart"], "sections_built": ["ode", "chart"],
  "fixes_applied": [{"section": "chart", "path": "/sections/chart/content/axes/x", "before": "T", "after": "t",
                     "reason": "The axis name must match the label of the input port."}],
  "polish_in_interface": ["Legend colors"]},
 "written": [
  {"path": "out/ode/series.json", "kind": "section_output", "bytes": 1840, "sha256": "5f2b51ca2fdc5baa31ec02e002f69aec7f7d1cd4c6c1dbec1c03a3a5bf2e4b4e"},
  {"path": "out/chart/figure.svg", "kind": "section_output", "bytes": 9312, "sha256": "9c56cc51b374c3ba189210d5b6d4bf57790d351c96c47c02190ecf1e430635ab"}]}
```

### 11.5 `status`
- `status --input <receta>` del líder deduce, solo a partir de la receta, el estado de cada sección, las claves del Almacén que aún faltan (con sus `questions`), el plan sugerido de especialistas a visitar (pasos de ruta) y un `summary` de 5 líneas como máximo ([status.schema.json](council/schemas/status.schema.json)). Nunca escribe.

<!-- example: status.stale.json -->
```json
{"recipe_id": "550e8400-e29b-41d4-a716-446655440000", "revision": 4,
 "sections": {"ode": {"status": "ready", "advisor_id": "symbolic"},
  "chart": {"status": "stale", "advisor_id": "plot", "reason": "user_lang changed from revision 1 to 2 after chart was validated."}},
 "storehouse_missing": [], "questions": [],
 "plan": [{"advisor_id": "plot", "command": "validate", "section": "chart"}],
 "summary": ["ode is ready.", "chart is stale: validate it again with plot.", "Then validate and build with the lead."]}
```

```mermaid
sequenceDiagram
  participant U as Usuario
  participant I as Intérprete
  participant L as Líder
  participant S as Symbolic
  participant P as Plot
  I->>L: hello --user-lang es
  L->>S: hello
  L->>P: hello
  L-->>I: directorio (disponibles), claves del Almacén
  I->>L: status --input receta
  L-->>I: storehouse_missing + questions
  I->>U: las preguntas compartidas, en una tanda
  U->>I: respuestas
  I->>L: search "resolver y graficar"
  L-->>I: ruta matched: symbolic, luego plot
  I->>S: explain, validate --section ode (proyección)
  S-->>I: ok + sello
  I->>P: explain, validate --section chart (proyección)
  P-->>I: ok + sello
  I->>L: validate --input receta
  L->>S: validate (contenido)
  L->>P: validate (contenido)
  Note over L: estructura, conjunto, construcción de prueba en carpeta temporal
  L-->>I: ok
  I->>L: build --input receta --out carpeta
  L->>S: build --section ode --out tmp/ode
  L->>P: build --section chart --out tmp/chart
  Note over L: verified, luego publicación atómica: committed
  L-->>I: informe con fixes_applied y written
  I->>U: el informe, en el idioma del usuario
```

## 12. Errores y recuperación

- Todo error del Consejo aparece en `diagnostics` como en C5S-AP 1.0, con `path` como JSON Pointer dentro de la receta (por ejemplo `/sections/chart/inputs/series`), y `error` es el primero, con su `exit_code`.
- **Un especialista que responde mal** (salida que no es JSON, un sobre de otro asesor o comando, `ok: true` con un contenido que rompe el esquema de su propia sección, o un `ask_user` fuera de su ámbito) es un error con `path` a su sección. El intérprete o el líder **DEBE** reintentar **una vez**; si vuelve a fallar, se detiene con `CNC-PRT-001`.
- **Un especialista ausente** cuando hay que validar o construir su sección: `CNC-AVL-002`; no se construye nada.

| Código | Severidad | Código de salida | Cuándo |
|---|---|---|---|
| `CNC-REG-001` | error | 2 | Un `advisor_id` no está en el registro local: no se inicia nada |
| `CNC-REG-002` | error | 2 | Una entrada del registro no está permitida: ruta absoluta, `..`, intérprete de órdenes o argumentos inseguros |
| `CNC-AVL-001` | aviso | — | Un especialista no respondió `hello`: `unavailable`, fuera del enrutamiento |
| `CNC-AVL-002` | error | 6 (`retryable: false`) | Falta el especialista de una sección cuando hay que validar o construir |
| `CNC-RTE-001` | aviso | — | `route.status` es `uncovered` |
| `CNC-RTE-002` | aviso | — | `route.status` es `ambiguous` y la elección no es del usuario |
| `CNC-ASK-001` | error | 5 | `route.status` es `ambiguous` y la elección es del usuario (`ask_user`) |
| `CNC-OWN-001` | error | 1 | Una sección asignada a un asesor que no es su dueño |
| `CNC-OWN-002` | error | 8 | Dos especialistas reclaman la misma sección (defecto de instalación) |
| `CNC-DEP-001` | error | 1 | Un ciclo entre secciones |
| `CNC-DEP-002` | error | 1 | Una entrada viene de una sección o puerto que no existe |
| `CNC-DEP-003` | error | 1 | La entrada no acepta el tipo de la salida |
| `CNC-STO-001` | error | 1 | Una clave del Almacén que el líder no definió |
| `CNC-STO-002` | error | 1 | Un valor del Almacén no coincide con su tipo |
| `CNC-STO-003` | error | 8 | Un especialista declara una clave del líder con otro tipo (defecto de instalación) |
| `CNC-STO-004` | error | 8 | Un especialista declara una clave que el líder no definió (defecto de instalación) |
| `CNC-SEAL-001` | error | 1 | Una sección sin sello (`draft`) cuando el líder valida o construye |
| `CNC-SEAL-002` | error | 1 | Un sello no coincide: la sección está `stale` |
| `CNC-SEC-001` | error | 1 | `build` con una sección `stale` |
| `CNC-SEC-002` | error | 1 | `build` con una sección `failed` |
| `CNC-PRT-001` | error | 8 | Un especialista respondió mal dos veces |
| `CNC-BLD-001` | error | 1 | Dos secciones escribirían el mismo archivo de salida |
| `CNC-BLD-002` | error | 1 | La construcción de prueba falló: válida pero no construible (qué sección o par) |
| `CNC-BLD-003` | error | 4 | `build` falló después de que `validate` aceptó la receta |
| `CNC-VER-001` | error | 3 | Versión incompatible: un `council_recipe` o una versión del protocolo que el líder no acepta |

## 13. Seguridad y confidencialidad

- Las secciones 9 y 10 de C5S-AP 1.0 se aplican a cada asesor del Consejo.
- **Ejecución:** solo lo que lista el registro local, sin intérprete de órdenes ni argumentos libres (sección 4). El registro se instala con la aplicación; ningún asesor puede agregarle nada.
- **Proyección:** un especialista ve solo su proyección (sección 7.4), así ningún área conoce el contenido de otra más allá de sus entradas declaradas.
- **Directorio:** el líder revela áreas, palabras clave, exclusiones, capacidades, puertos, claves del Almacén y formas de las secciones; nunca el interior de un especialista.
- **Sellos:** protegen la sesión contra errores (una sección marcada como validada que no lo estaba, o un cambio que pasó inadvertido); no son firmas y no protegen contra un intérprete deshonesto.
- **Escritura:** cada especialista escribe solo dentro de su `<tmp>/<sección>/`; solo el líder publica (sección 11).

## 14. Determinismo: la huella completa

- El producto depende solo de: las versiones del protocolo (C5S-AP y Consejo), el nombre y la versión de la aplicación del líder, la versión de cada asesor y el `schema_version` de cada sección, el sello de cada sección (que cubre su contenido, las revisiones y huellas de valor de sus claves del Almacén, y sus entradas) y el valor y la revisión de cada clave del Almacén (incluida la semilla).
- **La huella de construcción** es `"sha256:"` + el SHA-256 de la forma canónica RFC 8785 del objeto `{"council_fingerprint": "0.2", "c5s_ap": "1.0", "app": {name, version}, "advisors": {advisor_id: version}, "schemas": {sección: schema_version}, "sections": {sección: hash del sello}, "storehouse": {clave: {value, revision}}}`. La misma huella **DEBE** dar el mismo producto.
- El informe de ejemplo de la sección 11.4 lleva la huella real de [council-recipe.ready.json](council/examples/council-recipe.ready.json) con el líder `example-lead` 0.2.0.

## 15. Transporte

- El Consejo usa el transporte de C5S-AP 1.0: línea de comandos (OBLIGATORIA) y MCP (opcional), con el mismo sobre y `--user-lang` en cada llamada, también a cada especialista.
- **Un modo de proceso persistente queda fuera de alcance** hasta medirlo: la prueba de concepto mide el tiempo de arranque de los procesos, y solo si pesa más del 30 % del tiempo total se diseña un modo persistente, como extensión aparte.

## 16. Pruebas

**Pruebas de aceptación** (cada una es un caso de la prueba de contrato del Consejo):

| # | Prueba | Resultado esperado |
|---|---|---|
| 1 | Petición cubierta | El líder encuentra el especialista correcto (`matched`) |
| 2 | Petición ambigua | No elige en silencio (`ambiguous`) |
| 3 | Petición desconocida | `uncovered`, con alternativa |
| 4 | Sección incorrecta con forma válida | El especialista la rechaza aunque la estructura pase |
| 5 | Dependencia incorrecta | El líder detecta la incompatibilidad (`CNC-DEP-*`) |
| 6 | Cambia una sección | Sus dependientes quedan `stale` |
| 7 | Cambia un valor del Almacén | Las secciones que lo usaron quedan `stale` |
| 8 | Falta un especialista | Un error identificable, nada construido (`CNC-AVL-002`) |
| 9 | Construcción fallida | No se publica ningún resultado parcial; `--out` intacta |
| 10 | La misma receta otra vez | La misma huella y el mismo producto |
| 11 | Ejecución no autorizada | Rechazada antes de iniciar ningún proceso (`CNC-REG-*`) |

**Prueba de integración deliberada:** dos secciones válidas por separado pero incompatibles juntas (cada una pasa el `validate` de su especialista) **DEBEN** ser detenidas por el líder antes de construir, en el nivel de conjunto o en el construible («válido pero no construible» falla).

**Comparación con un solo asesor:** el mismo banco de peticiones, con un asesor y con el Consejo. Medir: recetas construidas sin intervención; errores que solo atrapa el nivel de contenido; errores que solo atrapa la construcción de prueba; preguntas al usuario (y las repetidas); llamadas; tokens del intérprete; tiempo total y peso del arranque de procesos; revalidaciones causadas por `stale`. El Consejo vale la pena solo si gana con claridad en al menos una de estas sin perder mucho en las demás.

## 17. Adopción: de un asesor a un Consejo

1. **Dividir por contratos, no por cantidad:** dar a un especialista solo un área con reglas propias y forma de sección propia.
2. **Mantener un solo ejecutable al principio** (`--advisor <id>` en el registro), para medir el Consejo sin el costo de distribuir procesos; separar uno o dos especialistas después, y volver a medir.
3. **Escribir la tarjeta de cada especialista:** `capabilities`, `needs_storehouse` y `sections` (por sección: `schema_version`, `section_schema_hash`, `inputs`, `outputs`), y su `explain --schema <sección>`.
4. **Escribir el líder:** las claves del Almacén, el enrutamiento, `status`, los cuatro niveles de validación, la construcción y la publicación.
5. **Implementar el sello** con RFC 8785 y comprobarlo con [seal-input.ode.json](council/examples/seal-input.ode.json) y [seal.ode.json](council/examples/seal.ode.json).
6. **Instalar el registro local** junto al líder.
7. **Pasar la prueba de contrato de C5S-AP 1.0** con cada asesor, y las pruebas de aceptación de la sección 16.

## Fuera de alcance / trabajo futuro

- **No en 0.2:** especialistas de terceros, líderes intermedios, comunicación entre especialistas, ejecución en paralelo, modo persistente, cachés y reanudación automática.
- **Rechazado:** memoria en el proceso del líder (solo se permite un `request_id` para correlacionar registros); reemplazar una sección fallida por un valor por defecto; correcciones automáticas que eligen un valor; interceptar el Almacén en el líder; una semilla inmutable; puntajes en el enrutamiento; un comando para compactar recetas grandes; la lista de herramientas de MCP como directorio.
- **Para después:** un SHA-256 de cada ejecutable en el registro; un comando `revise` para los cambios de opinión (mientras tanto, los sellos y `stale` lo cubren); compatibilidad por versión semántica; un `route_log` dentro de la receta para depurar; recetas en YAML (0.2 define solo JSON).

## Preguntas abiertas

Ninguna en esta revisión. Los comentarios y las preguntas nuevas van a los *issues* del repositorio.

## Anexos

- Esquemas JSON: [council/schemas/](council/schemas/) (registro, tarjeta de directorio y directorio, ruta, receta, entrada del Almacén, sello, `status`, informe de construcción). Reutilizan [schemas/1.0/](../schemas/1.0/) con `$ref`.
- Ejemplos: [council/examples/](council/examples/), con una receta completa, su proyección, una receta lista y su informe de construcción.
- Comprobación: [council/check_examples.py](council/check_examples.py) y [council/README.md](council/README.md).
- Diagramas: la sesión (sección 11) y los estados de una sección (sección 9.4).
