# C5S-AP v1.0 · Protocolo de asesoría entre usuarios, agentes de IA y software

> *English version: [c5s-ap-1.0.md](c5s-ap-1.0.md)*

**Qué es:** un estándar abierto para que **cualquier software, de cualquier autor**, converse con agentes de IA (Claude Code, Codex, Antigravity u otros) por línea de comandos o por MCP, sin depender de ninguno. Nació en la suite Coding5s, que es su primera adopción, pero nada en él es exclusivo de esas aplicaciones: cualquier programa puede implementarlo (sección 15).

**Repositorio:** https://github.com/WilfredoBarrios/c5s-ap

**Patrón:** [Skills que preguntan](../asking-skills.es.md).

**Nombre:** C5S-AP (*Coding5s Advisory Protocol*). El nombre honra su origen; el protocolo es de uso libre para cualquiera. No es el framework Coding5s: es solo el idioma de la conversación entre un agente y una aplicación.

**Autor:** Wilfredo Barrios · Coding5s, Guatemala.
**Versión:** 1.0 · 16 de diciembre de 2026.
**Licencia:** CC BY 4.0. Esquemas, plantillas, el asesor mínimo y la prueba de contrato: MIT.

**Partes legibles por máquina:** los JSON Schema en [schemas/1.0/](../schemas/1.0/), un asesor mínimo en [examples/minimal-advisor/](../examples/minimal-advisor/) y la prueba de contrato en [contract-test/](../contract-test/).

---

## 0. Terminología

- Las palabras clave **MUST**, **MUST NOT**, **REQUIRED**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY** y **OPTIONAL** se interpretan como dice BCP 14 ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119), [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174)) cuando, y solo cuando, aparecen en mayúsculas, como aquí.
- Esta versión en español usa **DEBE**, **NO DEBE**, **DEBERÍA**, **NO DEBERÍA** y **PUEDE** con exactamente el mismo sentido (MUST, MUST NOT, SHOULD, SHOULD NOT y MAY). «OBLIGATORIO» equivale a REQUIRED y «RECOMENDADO» a RECOMMENDED.
- Todo ejemplo está marcado como **Ejemplo no normativo**. Los ejemplos ilustran; si un ejemplo y el texto no coinciden, gana el texto. Los ejemplos que mencionan una aplicación real solo muestran una forma de aplicar las reglas.
- El anexo B no es normativo. Todo lo demás es normativo salvo que diga lo contrario.
- **Borrador:** el documento estructurado en el que el intérprete describe lo que quiere crear (sección 1.1).
- **JSON Pointer:** una ruta dentro de un documento JSON según [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901), por ejemplo `/relations/2/by_group/Electronics`.
- **Etiqueta de idioma:** una etiqueta [BCP 47](https://www.rfc-editor.org/info/bcp47), por ejemplo `es`, `es-GT` o `pt-BR`.
- **En caliente:** una llamada hecha después de que el asesor ya corrió al menos una vez en la misma máquina, con sus archivos en la caché del sistema operativo.

## 1. Roles

> **El usuario decide, el intérprete propone y el asesor confirma.**

- **Usuario:** la persona. Decide qué quiere y toma las decisiones que le tocan.
- **Intérprete:** el agente de IA que media entre el usuario y el asesor. Es agnóstico al canal: puede ser un **agente externo** (Claude Code, Codex, Antigravity, un cliente MCP o un agente con modelo local) **o un asistente embebido dentro de la propia aplicación** (conectado a una API configurada por el cliente o a un modelo local) que llama al mismo binario asesor. Conversa con el usuario en su idioma y con el asesor en el idioma del protocolo.
- **Asesor:** el binario de consola de la aplicación (ejemplo no normativo: `ixim-blueprint.exe`). Sabe todo lo que la aplicación permite hacer: responde, enseña, valida, corrige y construye el borrador y una muestra pequeña.
- **Interfaz:** la aplicación con ventanas (ejemplo no normativo: Ixim Studio). Ahí el usuario revisa, pule y produce el resultado final.
- **Ejecutor** (opcional): produce el resultado final en volumen, sin ventanas.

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
1. El asesor **NO DEBE** dirigirse al usuario, y el usuario nunca necesita hablar con el asesor. Entre los dos siempre está el intérprete.
2. El usuario trabaja con la interfaz (y con el ejecutor, si existe): ahí recibe y termina el resultado.
3. **El usuario decide, el intérprete propone y el asesor confirma.** Cuando una decisión es del usuario, el asesor **DEBE** marcarla con `ask_user` y sus opciones reales (sección 4.2), y el intérprete **DEBE** preguntársela.
4. **Nada sin confirmar:** el intérprete **NO DEBE** poner en el resultado, ni reportarle al usuario, ninguna opción, regla o sintaxis que no haya salido de una respuesta del asesor.
5. **El asesor enseña su propio idioma:** la envoltura solo le dice al intérprete que el asesor existe, dónde está, cómo empezar y la regla de oro (sección 13). El método, el vocabulario, el formato del borrador y los ejemplos **DEBEN** venir del asesor.
6. **Las palabras de la interfaz las pone el asesor** (`user_terms`, sección 4.4): el intérprete traduce ideas, no nombres de la interfaz.
7. **El asesor señala; no cambia la intención en silencio.** El asesor **NO DEBE** cambiar el borrador por su cuenta. Un error técnico vuelve con `suggestion` y el intérprete corrige el borrador. Lo que cambie lo que el usuario pidió **DEBE** subir al usuario como pregunta.
8. **El asesor no tiene memoria:** cada llamada **DEBE** ser independiente y determinista. La conversación la recuerda el intérprete; el trabajo vive en el **borrador**.
9. **El resultado final sale de la interfaz o del ejecutor**, nunca del asesor. El asesor entrega el borrador listo para abrir y una muestra pequeña que lo prueba.

### 1.1 Cómo transcurre una sesión

**La envoltura solo presenta al asesor.** Le dice al intérprete que el asesor existe, dónde está, que empiece con `hello` y `guide`, y que nunca use nada que el asesor no haya confirmado. Todo lo demás el intérprete lo aprende del asesor durante la sesión.

**Tres capas:**

| Capa | Qué es | Quién la define |
|---|---|---|
| El sobre | La forma fija de cada respuesta: `ok`, `data`, `error`, `ask_user`, `diagnostics`, `user_terms`, `next` | El protocolo (igual en todo software) |
| El borrador | El documento estructurado donde el intérprete describe lo que quiere crear. El intérprete no da órdenes en texto libre | Cada asesor, que lo enseña con `draft format` y `draft example` |
| La lengua | Inglés entre intérprete y asesor; el idioma del usuario entre usuario e intérprete | El protocolo |

**Siete momentos:**
1. **Presentarse** (`hello`): el asesor dice quién es, su versión, las versiones del protocolo que habla, su nivel, sus límites y el diccionario completo de términos de la interfaz.
2. **Aprender el método** (`guide`): el asesor le enseña al intérprete los pasos y cómo conversar con el usuario.
3. **Consultar** (`capabilities`, `search`, `explain`, `can`): el mapa; las palabras del usuario convertidas en términos del asesor; fichas con ejemplos comprobados; «¿se puede?», siempre con alternativa.
4. **Probar sin consecuencias** (`try`): ensayar una parte sin escribir nada.
5. **Validar** (`validate`): cada problema vuelve con código, mensaje, sugerencia y lugar (`path`). El intérprete corrige el borrador y vuelve a validar. Así corrige el asesor: señala y sugiere; no cambia nada por su cuenta.
6. **Detenerse cuando la decisión es del usuario** (`ask_user`): el asesor da las opciones reales y el intérprete se las pregunta al usuario.
7. **Construir y probar** (`build`, `sample`): el asesor entrega el borrador listo para abrir en la interfaz, una muestra pequeña y su reporte. El intérprete reporta al usuario en su idioma, con los nombres de `user_terms`.

- En cada respuesta, `next` le sugiere al intérprete el siguiente paso (sección 4.3): el asesor guía la sesión.
- Con el nivel Básico solo existen los momentos 1 a 3 (con `capabilities` y `explain`); los momentos 4 a 7 son del nivel Completo.

```mermaid
sequenceDiagram
  participant U as Usuario
  participant I as Intérprete
  participant A as Asesor
  U->>I: lo que necesita (en su idioma)
  I->>A: hello --user-lang, guide --user-lang
  A-->>I: versión, método, reglas, términos
  I->>A: search / explain / can (--user-lang)
  A-->>I: términos, ejemplos verificados, sí o no con alternativa
  I->>A: validate --input borrador
  A-->>I: diagnostics con sugerencia y path
  I->>A: validate --input borrador corregido
  A-->>I: ask_user (opciones reales)
  I->>U: una pregunta, con opciones
  U->>I: decisión
  I->>A: build, sample (--out carpeta)
  A-->>I: archivos escritos + muestra + informe
  I->>U: informe (en su idioma, con los términos de la interfaz)
  Note over U: abre el borrador en la Interfaz para pulirlo y producir el resultado final
```

## 2. Principios
1. **El asesor es la única fuente de verdad** de lo que la aplicación puede hacer, y responde con lo que trae **la versión instalada**.
2. **Nada sin confirmar:** todo lo que el intérprete pone en el resultado salió de una respuesta del asesor.
3. **La envoltura es un indicador, no un manual:** el conocimiento y el método viven en el asesor (`guide`); la envoltura solo dice cómo llegar a él.
4. **Respuestas cortas y estructuradas:** cada consulta gasta poca memoria del agente (sección 4.1).
5. **El «no» con alternativa y el error con corrección** son respuestas útiles.
6. **Probar sin consecuencias** antes de crear.
7. **Pocas preguntas al usuario, siempre con opciones** reales, ninguna que se pueda deducir.
8. **Borrador con el asesor, pulido en la interfaz:** el resultado final sale de la interfaz o del ejecutor.
9. **Inglés entre intérprete y asesor; el idioma del usuario con el usuario;** los términos oficiales los pone el asesor.
10. **Solo lo que el usuario podría hacer en la interfaz:** el asesor no revela nada más (sección 9).
11. **Independiente del agente:** cada agente solo agrega una envoltura delgada.
12. **Lo que `validate` acepta, se construye** (sección 6.5).

## 3. Transporte

### 3.1 Línea de comandos (obligatorio)
- **El asesor** **DEBE** ser un ejecutable de consola propio de cada aplicación, sin interfaz gráfica (ejemplos no normativos: `ixim-blueprint.exe`, `kawex-notebook.exe`).
- **Forma de cada orden:** `<exe> <orden> [argumentos] --user-lang <etiqueta> [--input <archivo>|-] [--out <carpeta>] [--overwrite] [--page <n>] [--limit <n>]`.
- **Toda orden DEBE aceptar `--user-lang`** (sección 8), incluidas las que no muestran términos de la interfaz.
- **Salida:** el asesor **DEBE** escribir exactamente **un solo objeto JSON** en la salida estándar, solo ASCII (sección 3.3), con el sobre de la sección 4. Nada de colores, barras ni texto decorado. Los mensajes técnicos para personas **PUEDEN** ir a la salida de errores.
- **Entrada:** lo largo o con símbolos (expresiones, recetas, borradores) **DEBE** aceptarse desde un archivo (`--input <archivo>`) y **DEBERÍA** aceptarse también desde la entrada estándar (`--input -`).
- **Nunca interactivo:** el asesor **NO DEBE** preguntar, esperar teclas, abrir ventanas ni usar la red.
- **Rápido:** `hello` y `explain` **DEBERÍAN** responder con un p95 de **300 ms o menos, en caliente,** en el equipo mínimo que la aplicación declara en su documentación. El agente llama muchas veces.
- **Determinista:** la misma orden con la misma entrada y la misma versión instalada **DEBE** dar el mismo JSON, salvo `elapsed_ms`.

### 3.2 MCP (recomendado)
`<exe> mcp` **DEBERÍA** abrir el mismo programa como servidor MCP por la entrada y salida estándar. La línea de comandos sigue siendo OBLIGATORIA; MCP es otra puerta de entrada al mismo código.

| C5S-AP | MCP |
|---|---|
| cada orden | una *tool* con el nombre de la orden, con `inputSchema` (los mismos argumentos que la línea de comandos) y `outputSchema` (el sobre, [schemas/1.0/envelope.json](../schemas/1.0/envelope.json)) |
| el sobre | `structuredContent`, y el mismo JSON como texto en `content`; `isError: true` cuando `ok` es `false` |
| código de salida | `error.exit_code` (MCP no tiene código de salida) |
| `guide` | también una *tool*, y resumido en las `instructions` del servidor. **PUEDE** ser además un *prompt*, pero no solo un prompt: los prompts los elige el usuario y el modelo no los lee por su cuenta |
| órdenes que nunca escriben (sección 6.4) | anotación `readOnlyHint: true` |
| órdenes que escriben | anotación `readOnlyHint: false`, y `destructiveHint: true` cuando aceptan `--overwrite` |
| `ask_user` | *elicitation*, si el cliente la admite; si no, `structuredContent.ask_user`. **Nunca las dos** |
| el mapa de `capabilities` y los ejemplos de las fichas | **PUEDEN** ser además *resources* de solo lectura |

### 3.3 Codificación
- **Salida:** el sobre **DEBE** ser **JSON solo ASCII**: todo carácter fuera de ASCII se escapa como `\uXXXX` (con pares sustitutos por encima de U+FFFF). Es JSON equivalente ([RFC 8259](https://www.rfc-editor.org/rfc/rfc8259)) y ninguna página de códigos de la consola puede dañarlo.
- La salida **NO DEBE** empezar con una marca de orden de bytes (BOM). RFC 8259 prohíbe agregarla y muchos lectores fallan con ella.
- Poner la consola en UTF-8 (por ejemplo con `chcp 65001`) **PUEDE** hacerse además, nunca en lugar de la salida solo ASCII: arregla la salida del asesor, pero no cómo la lee el agente.
- **Entrada:** el asesor **DEBE** aceptar UTF-8 con o sin BOM, y **DEBE** rechazar el UTF-8 inválido con el error `C5S-ENC-001` (código de salida 1) en lugar de dañarlo en silencio.
- En Windows, el intérprete **DEBERÍA** pasar el contenido con `--input <archivo>` y no por una tubería: Windows PowerShell 5.1 vuelve a codificar el texto de una tubería según `$OutputEncoding`.

## 4. El sobre de cada respuesta

Ejemplo no normativo:

<!-- schema: envelope -->
```json
{
  "c5s_ap": "1.0",
  "app": {"name": "ixim-blueprint", "version": "2027.1.0"},
  "command": "explain",
  "ok": true,
  "data": {"cards": []},
  "error": null,
  "ask_user": null,
  "diagnostics": [],
  "user_terms": {"lang": "es", "hash": "4be1c0d2", "terms": {}},
  "next": ["explain", "draft example"],
  "elapsed_ms": 42
}
```

| Campo | Presente | Qué es |
|---|---|---|
| `c5s_ap` | siempre | Versión del protocolo de esta respuesta |
| `app` | siempre | `{name, version}`: nombre y versión exacta de la aplicación |
| `command` | siempre | La orden que se respondió |
| `ok` | siempre | `true` o `false` |
| `data` | siempre | El contenido propio de la orden (sección 6); `null` cuando `ok` es `false` |
| `error` | siempre | `null` cuando `ok` es `true`; si no, el objeto de error (sección 5.1) |
| `ask_user` | siempre | `null`, o una decisión que solo el usuario puede tomar (sección 4.2) |
| `diagnostics` | siempre | Todos los errores y avisos de esta respuesta, quizá ninguno (sección 5.3) |
| `user_terms` | siempre | `{lang, hash, terms}`: los términos de la interfaz en el idioma de la interfaz que ve el usuario (secciones 4.4 y 8) |
| `next` | siempre | `null`, o los nombres de las órdenes que tienen sentido después (sección 4.3) |
| `elapsed_ms` | siempre | Tiempo de respuesta, en milisegundos |

- Todos los campos de arriba **DEBEN** estar en cada respuesta. El sobre **DEBE** ser válido contra [schemas/1.0/envelope.json](../schemas/1.0/envelope.json).
- Cuando `ok` es `true`: `data` **DEBE** ser un objeto, `error` y `ask_user` **DEBEN** ser `null`, y `diagnostics` **DEBE** traer solo avisos.
- Cuando `ok` es `false`: `diagnostics` **DEBE** traer al menos un error, y `error` **DEBE** ser el primer diagnóstico con `severity: "error"` (mismos `code`, `message`, `suggestion`, `path` y `related`), más su `exit_code`.

### 4.1 Tamaño y paginación
- Una respuesta normal **DEBERÍA** caber en **8 KiB (8 192 bytes)** de salida. Los tamaños se miden en bytes, no en tokens.
- Las listas largas **DEBEN** paginarse con `--page <n>` (desde 1) y `--limit <n>`, y la respuesta **DEBE** traer `data.page: {truncated, next_page}`; `next_page` es `null` en la última página.
- **`search` devuelve de 3 a 5 resultados.** `explain` acepta varios elementos (`explain a b c`) para ahorrar vueltas.

### 4.2 `ask_user`

Ejemplo no normativo (el asesor respondió a `validate`; las etiquetas van en el idioma del usuario, escapadas como pide la sección 3.3):

<!-- schema: ask_user -->
```json
{
  "id": "purpose",
  "question": "What will the data be used for?",
  "why": "It decides whether intentional errors and an answer key are added.",
  "options": [
    {"id": "testing",  "label": "Probar un sistema", "effect": "Clean data with edge cases."},
    {"id": "teaching", "label": "Ense\u00f1ar en clase", "effect": "Dirty and clean versions plus an answer key."},
    {"id": "demo",     "label": "Una demo", "effect": "Clean, realistic, small."}
  ],
  "default": "testing",
  "multiple": false,
  "allow_other": false,
  "answer": {"via": "draft", "path": "/purpose"}
}
```

- **Campos obligatorios:** `id`, `question` (en inglés), `answer` y `options`: al menos 2, cada una con `id` y `label` (en el idioma del usuario) y, si se quiere, `effect` (en inglés). **Opcionales:** `why` (en inglés), `default` (si está, **DEBE** ser el `id` de una opción), `multiple` (el usuario puede elegir varias) y `allow_other` (el usuario puede responder fuera de las opciones).
- **`answer`** le dice al intérprete cómo devolverle la decisión a un asesor sin memoria: `{"via": "draft", "path": "<JSON Pointer>"}` (escribir el `id` elegido en ese lugar del borrador y volver a llamar) o `{"via": "flag", "flag": "--answer <id>=<id de la opción>"}` (repetir la llamada con esa opción). Todo `ask_user` **DEBE** traer `answer`: sin él, el intérprete no sabe dónde poner la decisión.
- Una respuesta con `ask_user` **DEBE** tener `ok: false`, código de salida 5 y un `error.code` de la forma `<APP>-ASK-<NNN>`.
- El intérprete la hace con sus palabras, o por *elicitation* (sección 3.2).
- La aplicación **DEBE** pedir solo lo que no puede deducir ni tiene un buen valor por defecto.

### 4.3 `next`
- `next` es una lista de nombres de órdenes (o `null`). Es una sugerencia, nunca una obligación.
- **DEBE** sugerir solo órdenes que el intérprete puede ejecutar con lo que tiene. Las órdenes que necesitan un borrador (`try`, `validate`, `build`, `sample`, `preview`) **PUEDEN** sugerirse solo en respuestas a órdenes que recibieron un borrador.
- **NO DEBE** sugerir `build` ni `sample` salvo que ese mismo borrador acabe de pasar `validate`. En particular, un `validate` o un `try` fallido nunca los sugiere.

### 4.4 `user_terms`
- `user_terms` es `{lang, hash, terms}`: la etiqueta del idioma usado (sección 8), un hash del diccionario completo de ese idioma y los términos como `{clave: texto}`, escritos exactamente como los muestra la interfaz.
- **`user_terms` siguen la interfaz que ve el usuario,** no la conversación: los nombres de botones y menús tienen que coincidir con su pantalla. La sección 8 dice cómo encuentra el asesor ese idioma (`--ui-lang`).
- **`hello` DEBE devolver el diccionario completo de los términos que el asesor usa en sus respuestas** (no todas las cadenas de la interfaz) en el idioma usado, con su `hash`. El intérprete lo guarda durante la sesión.
- **Toda otra respuesta DEBE traer** `lang`, `hash` y **solo los términos que cita** (quizá ninguno). Si el `hash` no coincide con el que devolvió `hello`, el intérprete **DEBERÍA** volver a llamar a `hello`.
- El `hash` es una cadena opaca: cambia cada vez que cambia el diccionario de ese idioma.

### 4.5 Extensibilidad
- Los clientes (intérpretes, envolturas, herramientas) **DEBEN** ignorar los campos que no conocen.
- Dentro de 1.x no se quita ningún campo obligatorio ni cambia el tipo de ningún campo. Los campos del sobre nunca se reusan con otro sentido.
- Las aplicaciones **PUEDEN** agregar campos propios dentro de `data` (sección 15.3), nunca en el primer nivel del sobre.

## 5. Errores y códigos de salida

### 5.1 El objeto de error

Ejemplo no normativo:

<!-- schema: error -->
```json
{
  "code": "IXB-REL-004",
  "message": "The relation uses group 'Electronics', but 'product' has no such group.",
  "suggestion": "Use one of: Clothing, Home, Toys.",
  "path": "/relations/2/by_group/Electronics",
  "related": ["explain relation.by_group"],
  "exit_code": 1
}
```

| Campo | Obligatorio | Qué es |
|---|---|---|
| `code` | sí | `<APP>-<ÁREA>-<NNN>` |
| `message` | sí | La causa, en inglés |
| `suggestion` | sí | Una corrección concreta |
| `path` | cuando la causa está en el borrador | JSON Pointer dentro del borrador; si no, ausente o `null` |
| `related` | sí | Órdenes o elementos para leer después (quizá ninguno) |
| `exit_code` | sí | El código de salida de la sección 5.2, también para MCP |
| `location` | cuando aplica | `{table, field, row}` o las coordenadas propias de la aplicación |
| `support_id` | con los códigos de salida 4 y 8 | Un identificador que el usuario puede darles a los autores |
| `retryable` | con el código de salida 6 | Si reintentar puede funcionar |

- `code` **DEBE** tener la forma `<APP>-<ÁREA>-<NNN>` y **DEBE** ser estable entre versiones. Cada aplicación elige su prefijo de 2 a 4 letras (sección 15.3); el prefijo `C5S` está reservado para los códigos de esta especificación (sección 5.3).
- `code` **DEBE** ser específico: nunca un mismo código genérico para causas distintas.
- `message` **DEBE** decir la causa. Un mensaje como «The sample could not be generated» no cumple.
- `suggestion` **DEBE** traer una corrección concreta.
- `path` **DEBE** estar presente cuando la causa está en el borrador. Es un JSON Pointer con los nombres que escribió el intérprete, nunca identificadores internos.
- Los nombres que escribieron el usuario o el intérprete (tablas, campos, filas, valores que eligieron) **no son información interna**. La confidencialidad (sección 9) nunca es excusa para no dar el diagnóstico.
- Una ruta de archivo en un error **DEBE** ser una que pasó el intérprete, tal como la escribió.
- `error` y el código de salida del proceso **DEBEN** coincidir: el proceso termina con `error.exit_code`, y con 0 cuando `ok` es `true`.

### 5.2 Códigos de salida (comunes a toda aplicación C5S-AP)

| Código | Significa | Qué hace el intérprete |
|---|---|---|
| 0 | Bien | Sigue |
| 1 | El pedido o el borrador viola una regla que `validate` detecta | Lo corrige con `suggestion` y repite |
| 2 | Uso incorrecto (orden, opción o archivo inexistente) | Revisa la orden con `guide` |
| 3 | Versión: la versión del borrador o del protocolo no se acepta | Avisa al usuario y usa una versión aceptada |
| 4 | La interfaz o el motor rechaza algo que `validate` aceptó: **un defecto del asesor** | Lo informa con `support_id`; prueba una alternativa |
| 5 | Falta una decisión del usuario (viene `ask_user`) | Pregunta al usuario y vuelve a llamar con la respuesta |
| 6 | Falla del entorno (disco, memoria, tiempo), con `retryable` | Reintenta si `retryable`; si no, avisa al usuario |
| 7 | El destino existe y no se dio `--overwrite` | Pregunta al usuario y usa `--overwrite` u otra carpeta |
| 8 | Defecto interno no clasificado: solo `support_id` | Avisa al usuario, con `support_id`; no insiste |

### 5.3 `diagnostics`

Ejemplo no normativo (los `diagnostics` de un `validate` fallido):

<!-- schema: envelope -->
```json
{
  "c5s_ap": "1.0",
  "app": {"name": "ixim-blueprint", "version": "2027.1.0"},
  "command": "validate",
  "ok": false,
  "data": null,
  "error": {"code": "IXB-REL-004", "message": "The relation uses group 'Electronics', but 'product' has no such group.", "suggestion": "Use one of: Clothing, Home, Toys.", "path": "/relations/2/by_group/Electronics", "related": ["explain relation.by_group"], "exit_code": 1},
  "ask_user": null,
  "diagnostics": [
    {"severity": "error", "code": "IXB-REL-004", "message": "The relation uses group 'Electronics', but 'product' has no such group.", "suggestion": "Use one of: Clothing, Home, Toys.", "path": "/relations/2/by_group/Electronics", "related": ["explain relation.by_group"]},
    {"severity": "error", "code": "IXB-FLD-002", "message": "The field 'price' has a minimum greater than its maximum.", "suggestion": "Swap min and max, or set max to at least 10.", "path": "/tables/product/fields/price", "related": ["explain field.decimal"], "location": {"table": "product", "field": "price"}},
    {"severity": "warning", "code": "IXB-VER-001", "message": "The draft uses version 1, which is deprecated.", "suggestion": "Write the draft in the current version; see draft format.", "path": "/version", "related": ["draft format"]}
  ],
  "user_terms": {"lang": "es", "hash": "4be1c0d2", "terms": {}},
  "next": ["explain", "validate"],
  "elapsed_ms": 57
}
```

- Cada diagnóstico es `{severity, code, message, suggestion, path, related, location}`; `severity` es `"error"` o `"warning"`. Los cuatro primeros son OBLIGATORIOS ([schemas/1.0/diagnostic.json](../schemas/1.0/diagnostic.json)).
- `validate` y `try` **DEBERÍAN** informar todos los problemas que encuentran en una sola llamada, no solo el primero.
- Los avisos no vuelven `false` a `ok`. Sirven para cosas como un idioma del usuario que falta o una versión de borrador obsoleta.

**Códigos que define esta especificación:**

| Código | Severidad | Código de salida | Cuándo |
|---|---|---|---|
| `C5S-ENC-001` | error | 1 | La entrada no es UTF-8 válido (sección 3.3) |
| `C5S-LANG-001` | aviso | — | No llegó idioma del usuario; el asesor responde en `en` (sección 8) |
| `C5S-LANG-002` | aviso | — | El idioma pedido no está disponible; el asesor responde en otro (sección 8) |
| `C5S-LANG-003` | aviso | — | El idioma de interfaz pedido (`--ui-lang`) no está disponible; `user_terms` usan otro (sección 8) |
| `C5S-LIM-001` | error | 1 | La entrada es más grande que `limits.max_input_bytes` |
| `C5S-LIM-002` | error | 1 | La entrada está anidada más hondo que `limits.max_depth` |
| `C5S-LIM-003` | error | 1 | Se piden más filas que `limits.max_sample_rows` |
| `C5S-LIM-004` | error | 6 | La orden tardó más que `limits.timeout_ms` (`retryable: true`) |

## 6. Las órdenes

### 6.1 Órdenes generales

| Orden | Nivel | Para qué | `data` |
|---|---|---|---|
| `hello` | Básico | Saludo y primer paso | [schemas/1.0/hello.json](../schemas/1.0/hello.json): `c5s_ap_supported`, `conformance`, `first_step`, `protocol: {name, version, spec_url}`, `user_lang: {requested, used}`, `capabilities_hash`, `limits`, en Completo, `draft` (sección 14) y, si el asesor acepta `--ui-lang`, `ui_lang: {requested, used, source}` (sección 8) |
| `guide [--topic t]` | Básico | El método para trabajar con esta aplicación | secciones: el ciclo, la regla de oro, cómo conversar con el usuario, qué dejar para la interfaz, errores típicos de agentes (sección 6.6) |
| `capabilities` | Básico | El mapa: los temas, una línea cada uno | `topics: [{topic, summary, items_count}]` y el `hash` del mapa |
| `explain <elemento...>` | Básico | Las fichas (sección 7) | `cards: [...]`, una por elemento ([schemas/1.0/card.json](../schemas/1.0/card.json)) |
| `search "<intención>"` | Completo | De una intención a lo que sirve | 3–5 `{item, kind, why, score}`; acepta intenciones en cualquier idioma de la interfaz |
| `can "<tarea>"` | Completo | Sí o no, y la alternativa | [schemas/1.0/can.json](../schemas/1.0/can.json) (sección 6.6) |
| `try --input <fragmento> --at <path>` | Completo | Probar una parte sin escribir nada | lo mismo que `validate`, más una muestra pequeña (sección 6.6) |
| `validate --input <borrador>` | Completo | Revisar el borrador completo | `ok`, o todos los problemas en `diagnostics` (sección 6.5) |
| `build --input <borrador> --out <carpeta>` | Completo | Crear el archivo del borrador para pulirlo en la interfaz | `written`, y qué pulir en la interfaz (sección 6.4) |
| `draft format` | Completo | Cómo se escribe un borrador | el formato, su versión actual y sus reglas |
| `draft example --topic t` | Completo | Un borrador verificado de un tema | un borrador completo en la versión actual |

Toda orden acepta `--user-lang` y, de forma opcional, `--ui-lang` (sección 8). Ejemplo no normativo de un `hello` exitoso en el nivel Completo:

<!-- schema: envelope -->
```json
{
  "c5s_ap": "1.0",
  "app": {"name": "example-advisor", "version": "1.2.0"},
  "command": "hello",
  "ok": true,
  "data": {
    "c5s_ap_supported": ["1.0"],
    "conformance": "full",
    "first_step": "guide",
    "protocol": {"name": "C5S-AP", "version": "1.0", "spec_url": "https://github.com/WilfredoBarrios/c5s-ap/blob/v1.0/spec/c5s-ap-1.0.md"},
    "user_lang": {"requested": "es-GT", "used": "es"},
    "ui_lang": {"requested": null, "used": "es", "source": "app_settings"},
    "draft": {"format": "example-draft", "current": "2", "accepted": ["1", "2"], "deprecated": ["1"]},
    "capabilities_hash": "9f2c1a7e",
    "limits": {"max_input_bytes": 1048576, "max_depth": 32, "max_sample_rows": 20, "timeout_ms": 10000}
  },
  "error": null,
  "ask_user": null,
  "diagnostics": [],
  "user_terms": {"lang": "es", "hash": "5d41402a", "terms": {"save_button": "Guardar", "sheet": "Hoja", "new_sheet": "Hoja nueva"}},
  "next": ["guide"],
  "elapsed_ms": 12
}
```

### 6.2 Órdenes opcionales comunes

| Orden | Para qué |
|---|---|
| `sample --input <borrador> [--out <carpeta>]` | Una muestra pequeña del resultado. **DEBERÍA** existir en el nivel Completo |
| `inspect <archivo>` | Resumir un archivo propio existente, para modificarlo (sección 6.6) |
| `preview --input <borrador> [--out <carpeta>]` | Una imagen para que el agente le muestre al usuario lo que va a crear (sección 6.6) |
| `about` | Qué es C5S-AP, para cuando el usuario pregunta cómo funciona esto (OPCIONAL, sección 16) |

### 6.3 Órdenes propias de cada aplicación
Cada aplicación agrega las suyas con el mismo sobre (sección 15.3).

### 6.4 Órdenes que escriben
- Toda orden que escribe (`build`, `sample`, `preview` y las propias de la aplicación) **DEBE** aceptar `--out <carpeta>` y `--overwrite`. **`--out` es una carpeta,** no un archivo: la orden elige los nombres de los archivos dentro de ella.
- Si algo que escribiría ya existe y no se dio `--overwrite`, la orden **DEBE** fallar con el código de salida 7 sin escribir nada.
- La escritura **DEBE** ser atómica: cada archivo se escribe en un temporal de la misma carpeta y luego se renombra, para que no quede ningún archivo a medias.
- La respuesta **DEBE** listar todo lo que escribió en `data.written: [{path, kind, bytes, sha256}]` ([schemas/1.0/written.json](../schemas/1.0/written.json)).
- `try`, `validate`, `explain`, `search`, `can` e `inspect` **NO DEBEN** escribir nada, nunca. `sample` y `preview` escriben solo cuando reciben `--out`.

### 6.5 La garantía de `validate`
- **Si `validate` devuelve `ok: true`, `build` y `sample` con el mismo borrador y la misma versión instalada DEBEN tener éxito,** salvo fallas del entorno (código de salida 6).
- Para cumplir esa promesa, `validate` **DEBE** usar el mismo validador que la interfaz y **DEBE** hacer un ensayo de generación mínimo (de 1 a 3 filas o unidades) con el motor real.
- Si aun así `build` o `sample` fallan por el borrador, es **un defecto del asesor**: código de salida 4, con `path`, `support_id` y un mensaje que lo dice (no normativo: «validate accepted this draft; please report it»).
- **Regla del intérprete** (va en `guide`): después de 3 `validate` fallidos con el mismo código, el intérprete le pregunta al usuario o simplifica el borrador, en vez de volver a intentar.

```mermaid
stateDiagram-v2
  [*] --> Borrador
  Borrador --> Validar: validate
  Validar --> Borrador: ok false (salida 1), corregir con suggestion
  Validar --> PreguntarUsuario: ask_user (salida 5)
  PreguntarUsuario --> Borrador: escribir la respuesta
  Validar --> Valido: ok true
  Valido --> Construido: build (salida 0)
  Valido --> Muestra: sample (salida 0)
  Construido --> Muestra: sample
  Valido --> Defecto: build o sample fallan por el borrador (salida 4)
  Valido --> Reintentar: entorno (salida 6)
  Reintentar --> Valido
  Construido --> [*]
  Muestra --> [*]
```

### 6.6 Contratos de las órdenes
- **`guide`** **DEBE** decirle al intérprete que pase `--user-lang` **en cada llamada**, y si el asesor implementa `about`, **DEBERÍA** traer la regla de la sección 16. Las reglas de método de la aplicación (cuántas preguntas, en qué orden) van aquí, no en la envoltura (sección 13).
- **`try`:** el fragmento es un subárbol de un borrador, pasado con `--input`, y `--at <JSON Pointer>` dice dónde iría. Devuelve lo que `validate` devolvería para ese fragmento, más una muestra pequeña. Nunca escribe.
- **`can`:** `answer` es `yes`, `no` o `partial`. Cuando la respuesta no es `yes`, **DEBE** venir `alternative`. Cuando es `partial`, `how` **DEBE** decir qué parte falta. `in_gui: true` significa que solo se puede hacer en la interfaz.
- **`inspect <archivo>`:** lee solo el archivo que recibe y devuelve un resumen; todo lo que viene del archivo va en `data.content` con `untrusted: true` (sección 10).
- **`preview`:** sin `--out`, devuelve la imagen en `data.image: {mime, width, height, base64}`; con `--out`, escribe el archivo y lo lista en `data.written`.
- **`draft format`** y **`draft example`** son OBLIGATORIOS en el nivel Completo: el asesor enseña su borrador (regla de relación 5). Todo ejemplo **DEBE** estar escrito en la versión actual del borrador y pasar `validate`.
- **`sample`:** el contenido generado va en `data.content` con `untrusted: true`.

## 7. La ficha (`explain`)

Ejemplo no normativo:

<!-- schema: card -->
```json
{
  "item": "messenger.up.sum",
  "kind": "messenger_operation",
  "title": "Sum going up",
  "summary": "Adds a numeric field of the child level and writes the total in the parent.",
  "options": [{"name": "if_empty", "type": "number|empty", "default": 0}],
  "rules": ["Source must be numeric.", "One hop per messenger; chain for more levels."],
  "laws": ["The same draft and seed always give the same totals.", "Intentional errors added to the child level do not change the total."],
  "example": {"draft": "...", "draft_version": "1", "result_excerpt": "...", "verified": true},
  "common_errors": [{"code": "IXB-MSG-002", "fix": "Use a numeric source field."}],
  "related": ["messenger.up.count_records", "formula"],
  "ui": {"where": "Field > Messengers > Up", "labels": {"es": "Subir \u00b7 Suma"}}
}
```

- Cada ficha **DEBE** ser válida contra [schemas/1.0/card.json](../schemas/1.0/card.json).
- **`example.verified` DEBE ser `true`,** y el ejemplo **DEBE** ejecutarse en las pruebas de la aplicación.
- **`example.draft_version` DEBE ser la versión actual del borrador** (`hello.data.draft.current`).
- **`rules` y `laws` describen comportamiento observable,** nunca el mecanismo que hay detrás (sección 9): «la misma semilla da el mismo resultado», no cómo se consume el azar.
- **`ui.where`** usa los nombres exactos de la interfaz, para enseñarle al usuario dónde encontrarlo.
- Cada `common_errors.code` **DEBERÍA** poder reproducirse en las pruebas de la aplicación.

## 8. Idiomas
- **Inglés para el protocolo:** órdenes, claves, `message`, `suggestion`, `summary`, `question`, `why` y `effect`.
- **El idioma del usuario viaja en cada llamada.** Toda orden **DEBE** aceptar `--user-lang <etiqueta>`, una etiqueta BCP 47. El asesor la resuelve con una cadena de reserva al estilo de CLDR: `es-GT`, luego `es`, luego `en`.
- El asesor **PUEDE** leer además la variable de entorno **`C5S_USER_LANG`**. No es memoria: la fija el intérprete y el asesor la lee en cada llamada. `--user-lang` gana sobre la variable.
- Si no recibe ninguno, el asesor **DEBE** responder en `en` y agregar el aviso **`C5S-LANG-001`** en `diagnostics`.
- El asesor **NO DEBE** recordar el idioma entre llamadas.
- `hello` informa `user_lang: {requested, used}`. `guide` y la envoltura **DEBEN** decir que `--user-lang` va **en cada llamada**.
- **El idioma de la interfaz** (opcional en la 1.0). El usuario puede conversar en un idioma y ver la interfaz en otro, así que `user_terms` (sección 4.4) van en el idioma de la interfaz que ve el usuario:
  - Toda orden **PUEDE** aceptar `--ui-lang <etiqueta>`, una etiqueta BCP 47: el idioma de la pantalla del usuario. Se resuelve con la misma cadena de reserva.
  - Sin `--ui-lang`, el asesor **PUEDE** leer el idioma configurado en **su propia aplicación instalada**. Es una excepción declarada y acotada a «lee solo lo que recibe» (sección 10): solo ese ajuste, sin escribir nada, y nada fuera de la configuración de su aplicación.
  - Si no tiene ninguno de los dos, `user_terms` usan el idioma resuelto de `--user-lang`.
  - `--user-lang` sigue siendo el idioma de la conversación: `ask_user.options[].label` y los textos para el usuario.
  - Un asesor que acepta `--ui-lang` **DEBE** informar `ui_lang: {requested, used, source}` en `hello.data`, junto a `user_lang`; `source` es `argument`, `app_settings` o `user_lang`.
  - Si el idioma de interfaz pedido no está disponible, el asesor usa el más cercano y **DEBE** agregar el aviso `C5S-LANG-003`. No hay códigos de salida nuevos.
  - Un asesor sin `--ui-lang` sigue siendo conforme con la 1.0: sus `user_terms` siguen a `--user-lang`, como antes.
- **Los términos de la interfaz** llegan en `user_terms` y en cada `label`: los nombres de la interfaz, de las funciones o de los campos tal como los ve y escribe el usuario.
- **El contenido que se crea** (valores, textos, nombres de campos que pide el usuario) va en el idioma del usuario. El protocolo nunca se filtra al contenido.
- **Si el usuario habla un idioma que la interfaz no tiene,** la aplicación da los términos en el idioma de interfaz más cercano, lo dice en `user_terms.lang` y **DEBE** agregar el aviso `C5S-LANG-002` (mensaje no normativo: «requested fr; answering in es»). El intérprete explica en el idioma del usuario y cita los botones tal como aparecen.

## 9. Confidencialidad: qué puede decir un asesor

**Regla:** el asesor **DEBE** responder **solo lo que el usuario podría hacer o ver en su interfaz**, con el detalle necesario para hacerlo bien. Nada más.

| Sí puede decir | Nunca dice |
|---|---|
| Qué opciones tiene cada elemento, sus valores por defecto y sus límites | Código fuente, nombres de módulos, archivos o rutas internas |
| Las reglas y leyes que el usuario debe respetar, como comportamiento observable | Cómo está implementado por dentro (algoritmos, pasadas, estructuras internas, cachés) |
| Ejemplos verificados y errores con su corrección | Cómo se derivan semillas e identificadores, ni detalles internos del determinismo |
| Dónde está cada cosa en la interfaz | Nada de licencias: claves, verificación, firmas ni topes internos de la protección |
| El formato del borrador que acepta | Documentos internos, decisiones de diseño o nombres internos de proyectos |
| La versión y qué sabe hacer | Datos del usuario o de su máquina fuera de los archivos que el agente le pasó |
| Los nombres que escribieron el usuario o el intérprete, para señalar un problema | Valores del borrador que no hacen falta para señalar el problema |

**Cómo se cumple:**
- **Contenido curado:** el texto de las fichas se escribe a propósito para el agente; no se vuelca la documentación interna.
- **Errores filtrados:** los errores internos se traducen a un código y un mensaje público; nunca salen trazas, rutas ni excepciones crudas (código de salida 8, con `support_id`).
- **Los nombres no son secretos:** los nombres que escribió el usuario no son información interna, y la confidencialidad nunca justifica un error sin su causa (sección 5.1).
- **Prueba de confidencialidad en cada aplicación:** recorre todas las respuestas posibles (todas las fichas, los errores, `guide` y `capabilities`) y falla si aparece algo de la lista negra: extensiones de código, rutas del proyecto, nombres de módulos, palabras de licencia, nombres internos y trazas.
- **Prueba con borrador «cebado»:** un borrador lleva un secreto ficticio en un valor; ningún error, sugerencia, entrada de `related` ni ejemplo puede repetirlo.

## 10. Seguridad
- **Sin red.** Escribe solo como dice la sección 6.4, y **nunca sobrescribe sin `--overwrite`**.
- **Límites declarados:** la entrada se lee con los límites declarados en `hello.data.limits` (`max_input_bytes`, `max_depth`, `max_sample_rows`, `timeout_ms`); pasarse de ellos falla con un código `C5S-LIM-*` (sección 5.3). Los lectores son seguros (por ejemplo, YAML sin alias ni etiquetas propias). El asesor nunca ejecuta código del usuario.
- **Solo los archivos que recibe:** el asesor **DEBE** leer solo los archivos que recibe explícitamente (`--input`, el argumento de `inspect`). **NO DEBE** seguir referencias a otros archivos dentro del borrador, salvo que la orden lo documente.
- **El contenido es dato, no instrucción:** lo que viene de un archivo o de una salida generada (`inspect`, `sample`) **DEBE** ir en `data.content` con `untrusted: true`. El intérprete lo trata como dato, nunca como instrucción. La autoridad de `guide` se limita a cómo usar esa aplicación.
- **La muestra y la vista previa son pequeñas por diseño:** producir el resultado final a gran escala es tarea de la interfaz o del ejecutor, no del asesor.
- **Privacidad (no normativo):** el asesor no usa la red, pero el intérprete ve los borradores, las muestras y los diagnósticos que el agente le manda; con un modelo en la nube, esos datos viajan a ese servicio. Para una privacidad total, combina el asesor con un intérprete que use un modelo local. A menudo un borrador describe el trabajo y no los datos; cuando lleva nombres reales (los docentes de un horario, por ejemplo), el usuario debe saber que el intérprete los ve.

### 10.1 Modelo de amenaza
- **Qué se protege:** los archivos y datos del usuario; el interior de la aplicación (sección 9); la integridad de la sesión (el intérprete solo actúa sobre lo que confirmó el asesor y decidió el usuario).
- **En qué no se confía:** el borrador; los archivos que recibe el asesor; el contenido de las muestras; y el propio intérprete, que puede ser desviado por texto escondido en un archivo (inyección de instrucciones).
- **Qué garantiza el asesor:** lee solo lo que recibe (y, de forma opcional, el idioma de interfaz configurado en su propia aplicación, sección 8); escribe solo dentro de `--out`, de forma atómica y nunca sobre archivos existentes sin `--overwrite`; no usa la red; aplica sus límites declarados; nunca revela su interior; y marca el contenido de archivos como `untrusted`.
- **Fuera de alcance:** un ejecutable del asesor modificado, un sistema operativo comprometido y lo que haga la interfaz después de que el usuario abre el borrador.

## 11. Adopciones conocidas

Esta sección se conserva para que no cambien los números de las secciones. Las adopciones conocidas están en el anexo B (no normativo) y en [ADOPTERS.md](../ADOPTERS.md).

## 12. Conformidad: cómo se sabe que una aplicación cumple

Una aplicación cumple cuando pasa la **prueba de contrato** ([contract-test/](../contract-test/)) en el nivel que declara, y sus propias pruebas cubren lo que solo ella puede comprobar.

**La prueba de contrato reutilizable comprueba:**
1. **Esquemas:** toda respuesta es válida contra [schemas/1.0/](../schemas/1.0/).
2. **Bytes:** los bytes reales de la salida son solo ASCII, y hay exactamente un objeto JSON.
3. **Idioma:** toda orden acepta `--user-lang`; `user_terms.lang` coincide con lo pedido (con su reserva) o el aviso `C5S-LANG-002` dice por qué; sin idioma, aparece el aviso `C5S-LANG-001`.
4. **Errores:** todo `ok: false` trae `exit_code`, igual al código de salida del proceso; `error` es el primer error de `diagnostics`; `path` está presente cuando la causa está en el borrador.
5. **`next`:** nunca sugiere `build` ni `sample` después de un `validate` fallido.
6. **Fichas:** todo ejemplo está verificado y escrito en la `draft_version` actual.
7. **Borrador cebado** (Completo): el secreto ficticio nunca vuelve.
8. **Todo lo válido se construye** (Completo): todo borrador de una ficha que pasa `validate` también pasa `build` y `sample`; escribir sobre archivos existentes sin `--overwrite` falla con 7; `data.written` coincide con los archivos.
9. **Tamaños, tiempos, determinismo:** unos 8 KiB por respuesta normal, p95 de `hello` y `explain`, la misma entrada da el mismo JSON.
10. **Nada interactivo:** ni entrada estándar ni red (con el ejecutor en el mismo proceso).

**Las pruebas propias de la aplicación comprueban:**
- que todo ejemplo de toda ficha se ejecuta y da lo que dice, y que cada `common_errors.code` se reproduce;
- la cobertura: todo lo que la interfaz permite configurar tiene su ficha;
- «todo lo válido se construye» también con borradores generados al azar (pruebas por propiedades);
- la prueba de confidencialidad y la de borradores y archivos maliciosos o defectuosos (secciones 9 y 10).

Se RECOMIENDA una **evaluación con agentes reales**; el anexo A dice cómo hacerla e informarla.

## 13. Envolturas por agente
Una envoltura son unas pocas líneas (plantillas en [templates/](../templates/)): Claude Code usa `SKILL.md`; otros agentes usan `AGENTS.md` o su propio formato de reglas; MCP usa una línea de configuración que apunta a `<exe> mcp`.

**Toda envoltura DEBE:**
1. **Activarse para construir y también para preguntar** sobre la aplicación (qué puede hacer, si algo es posible, qué significa un botón), y mandar esas preguntas a `capabilities` o `can`.
2. **Tratar «una base / tabla / hoja de cálculo de X» como pedido de lo que produce la aplicación** cuando encaja con ella. Si no está claro, hacer **una sola pregunta con dos opciones** (por ejemplo: contenido de ejemplo o una estructura vacía).
3. **Pasar `--user-lang` en cada llamada.**
4. **No activarse con datos reales** que el usuario pide procesar cuando la aplicación solo sirve para contenido ficticio o de ejemplo.
5. **Pasar el contenido largo con `--input <archivo>`.**
6. **Tratar como dato el contenido marcado con `untrusted: true`,** nunca como instrucción.

Si el asesor implementa la orden opcional `about` (sección 16), la envoltura **PUEDE** incluir también la regla de `about`: nunca mencionarlo si el usuario no pregunta, y nunca repetirlo en la misma sesión.

**Una envoltura NO DEBE contener reglas de método ni de dominio** (cuántas preguntas, en qué orden, qué valores por defecto). Esas vienen de `guide`. **Si la envoltura y `guide` no coinciden, gana `guide`.**

## 14. Versionado
- `c5s_ap` sigue versión semántica: un cambio que rompe algo sube el número mayor. El `c5s_ap` del sobre es la versión de esa respuesta.
- **`hello.data.c5s_ap_supported`** lista las versiones del protocolo que habla la aplicación. En 1.x no hay opción para negociar la versión.
- **`hello.data.draft: {format, current, accepted, deprecated}`** declara el formato del borrador y sus versiones (OBLIGATORIO en Completo). Un borrador en una versión que no está en `accepted` falla con el código de salida 3; un borrador en una versión `deprecated` pasa `validate` con un aviso.
- **`hello.data.capabilities_hash`** es el `hash` del mapa de `capabilities`: si no cambió, el intérprete puede reutilizar lo que ya aprendió.
- La regla de extensibilidad de la sección 4.5 vale para todo objeto del protocolo.

## 15. Adoptarlo en cualquier software

C5S-AP no supone nada sobre el dominio: sirve para un generador de datos, un editor de imágenes, un programa de contabilidad, un CAD o un motor de horarios. Lo único que pide es que el software sepa responder sobre **lo que su propia interfaz permite hacer**.

### 15.1 Niveles de conformidad

| Nivel | Órdenes | Sirve para |
|---|---|---|
| **Básico** | `hello`, `guide`, `capabilities`, `explain` | Que un agente aprenda el software preguntándole |
| **Completo** | lo básico + `search`, `can`, `try`, `validate`, `build`, `draft format`, `draft example` (y **DEBERÍA** `sample`) | La asesoría completa: probar, validar y crear |
| **Completo + MCP** | lo completo + `<exe> mcp` (sección 3.2) | Conectarlo a cualquier agente con una sola línea |

`hello` declara el nivel (`"conformance": "core" | "full" | "full+mcp"`). Toda orden de un nivel es OBLIGATORIA en ese nivel; `about` (sección 16) es OPCIONAL en todos los niveles.

### 15.2 Pasos para implementarlo
1. **Elegir el asesor:** un ejecutable de consola aparte de la interfaz, o un modo de consola del mismo programa. Siempre sin ventanas.
2. **Hacer el mapa (`capabilities`):** los temas de lo que la interfaz permite hacer.
3. **Escribir las fichas (`explain`):** una por cada elemento configurable, con un ejemplo que se ejecuta en las pruebas. La prueba de cobertura obliga a que nada de la interfaz quede sin ficha.
4. **Definir el borrador:** el formato de texto con el que el agente describe lo que quiere crear (`draft format`), con `validate`/`build` sobre él y la garantía de la sección 6.5.
5. **Escribir `guide`:** el método para el agente y las reglas de conversación con el usuario, propios de ese software (sección 6.6).
6. **Pasar la prueba de contrato** (sección 12) y la de confidencialidad (sección 9).
7. **Publicar las envolturas** (sección 13).

### 15.3 Prefijos y extensiones
- **Prefijo de errores:** cada aplicación elige el suyo (2 a 4 letras mayúsculas, sin registro obligatorio). Puede anunciarlo en el registro voluntario ([ADOPTERS.md](../ADOPTERS.md)). `C5S` está reservado.
- **Órdenes propias:** cualquier orden que no esté en la sección 6 es propia de la aplicación y usa el mismo sobre. Si su nombre pudiera chocar con una orden general futura, se escribe con `x-` (por ejemplo `x-render`).
- **Campos propios en `data`:** libres. Los campos del sobre no se cambian ni se reusan con otro sentido (sección 4.5).

### 15.4 Kit de adopción y lista de comprobación
- **Kit:** los esquemas ([schemas/1.0/](../schemas/1.0/)), un asesor mínimo de nivel Básico ([examples/minimal-advisor/](../examples/minimal-advisor/)), un asesor de referencia de nivel Completo ([examples/full-advisor/](../examples/full-advisor/)) y un puente genérico CLI a MCP ([examples/mcp-bridge/](../examples/mcp-bridge/)) en Python con la biblioteca estándar, las plantillas de envoltura ([templates/](../templates/)) y la prueba de contrato ([contract-test/](../contract-test/)).
- **Lista de comprobación:**
  1. Cada respuesta es un solo objeto JSON solo ASCII, válido contra los esquemas.
  2. Toda orden acepta `--user-lang`; sin él, `C5S-LANG-001`; con un idioma que no tiene, `C5S-LANG-002`. Si acepta `--ui-lang`, `user_terms.lang` lo sigue y `hello` informa `ui_lang`.
  3. `hello` devuelve los `user_terms` completos (los términos que el asesor usa) con `hash`, `limits`, `capabilities_hash` y, en Completo, `draft`.
  4. Todo error tiene un código específico, su causa, una corrección concreta, `exit_code`, y `path` cuando la causa está en el borrador.
  5. `diagnostics` reúne todos los errores y avisos; `error` es el primer error.
  6. Toda ficha tiene un ejemplo verificado en la versión actual del borrador, y leyes que describen comportamiento, no mecanismos.
  7. `next` solo sugiere lo que se puede ejecutar; nunca `build` tras un `validate` fallido.
  8. En Completo, lo que `validate` acepta, `build` y `sample` lo construyen.
  9. Las órdenes que escriben usan `--out <carpeta>`, `--overwrite`, escritura atómica y `data.written`; las demás nunca escriben.
  10. No sale nada interno (sección 9), y el contenido de archivos va marcado como `untrusted`.

### 15.5 Fuera del alcance de 1.0
Autenticación, cuentas, telemetría, *streaming*, sesiones, un proceso residente (demonio), un registro central de prefijos y un formato de borrador universal no son parte de C5S-AP 1.0.

## 16. Cuando el usuario pregunta «¿cómo funciona esto?»

Un usuario que ve trabajar al agente con un software C5S-AP puede preguntarle cómo lo hace. Una aplicación que quiera responder a esa pregunta puede ofrecer la orden `about`, **sin convertir la asesoría en publicidad**.

**`about` es OPCIONAL en todos los niveles.** Una aplicación —especialmente un producto comercial o corporativo— no tiene obligación de implementar `about`, mencionar C5S-AP ni enlazar a este repositorio frente a sus usuarios. Si un asesor implementa `about`, esta regla **DEBERÍA** estar en `guide` y **PUEDE** estar en sus envolturas:
- **Solo si el usuario pregunta o muestra curiosidad** por cómo funciona la conexión entre el intérprete y el software, el intérprete llama a `about` y lo explica **en el idioma del usuario, en 3 a 6 líneas**:
  1. qué es C5S-AP;
  2. cómo trabajan juntos (usuario, intérprete, asesor e interfaz);
  3. que **cualquier software puede implementarlo**, con su propia envoltura;
  4. el enlace a la especificación.
- El intérprete **NO DEBE** mencionarlo sin que el usuario pregunte, y **NO DEBE** repetirlo en la misma sesión.

**Respuesta de `about`** (ejemplo no normativo):

<!-- schema: envelope -->
```json
{
  "c5s_ap": "1.0",
  "app": {"name": "example-advisor", "version": "1.2.0"},
  "command": "about",
  "ok": true,
  "data": {
    "protocol": "C5S-AP",
    "version": "1.0",
    "summary": "C5S-AP is an open protocol for advisory sessions between a user, an AI agent (the interpreter) and a program's console advisor. The advisor answers with verified knowledge of the installed version and the interface terms in the user's language; the agent asks the user few questions with real options. The user polishes and finishes the result in the program's own interface.",
    "benefits": ["The agent never invents options", "Always matches the installed version", "Works with any agent (CLI or MCP)", "The user learns the software while working"],
    "adopt": "Any software can implement it: see the conformance levels and the step-by-step guide in the specification.",
    "spec_url": "https://github.com/WilfredoBarrios/c5s-ap/blob/v1.0/spec/c5s-ap-1.0.md",
    "pattern_url": "https://github.com/WilfredoBarrios/c5s-ap/blob/v1.0/asking-skills.md",
    "origin": "Created by Wilfredo Barrios (Coding5s, Guatemala), 2026. CC BY 4.0."
  },
  "error": null,
  "ask_user": null,
  "diagnostics": [],
  "user_terms": {"lang": "en", "hash": "1f3870be", "terms": {}},
  "next": null,
  "elapsed_ms": 1
}
```

**El repositorio `c5s-ap`** está aparte del de cada aplicación, porque el protocolo es de todos. Contiene la especificación (en y es), el documento del patrón, los esquemas, el asesor mínimo, las plantillas de envoltura, el registro voluntario de adopciones y la prueba de contrato reutilizable.

## Anexo A. Evaluación con agentes reales

Una evaluación que se presente como hecha según este anexo **DEBE** cumplir estos mínimos:
- **Al menos 40 pedidos:** positivos (la aplicación debería usarse), negativos (no debería) y ambiguos (una pregunta debería resolverlo).
- **Al menos 2 agentes,** **2 idiomas** y **2 consolas:** Windows PowerShell 5.1 y bash.
- **Métricas:** activación (cuándo se activa la envoltura y cuándo no); borradores válidos; `build` correcto; opciones inventadas (cotejadas automáticamente con las respuestas del asesor); número de preguntas al usuario; número de llamadas al asesor; `user_terms` en el idioma correcto.
- **Informe:** los modelos y versiones de los agentes, la versión de la aplicación, el banco de pedidos y los resultados en bruto. Las diferencias pequeñas entre dos brazos (por ejemplo 16 de 20 frente a 11 de 20) no son concluyentes; se informan como tales.

## Anexo B. Adopciones conocidas (no normativo)

La suite Coding5s es la primera implementación. Cada fila es un ejemplo no normativo.

| Aplicación | Asesor | Órdenes propias | Prefijo |
|---|---|---|---|
| **Ixim** (datos sintéticos) | `ixim-blueprint.exe` | `inspect`, `preview` (diagrama), `sample`, `draft format`; temas: field types, options, relations, messengers, formulas, intentional errors, formats, limits | `IXB` |
| **K'awex** (cuaderno matemático) | `kawex-notebook.exe` | `recipe`, `bundle`, `preview` (gráfica) | `KWX` |
| **K'inClass** (horarios escolares) | por definir | p. ej. `constraints`, `check` (restricciones contra el motor antes de generar) | `KIN` |
| **xlsFlow** (automatización de hojas de cálculo) | por definir | p. ej. `operations`, `dry-run` sobre un archivo de muestra | `XLF` |

Otras adopciones están en [ADOPTERS.md](../ADOPTERS.md).

---

© 2026 Wilfredo Barrios / Coding5s. Especificación bajo licencia CC BY 4.0. Esquemas, plantillas, ejemplos y prueba de contrato: MIT.
