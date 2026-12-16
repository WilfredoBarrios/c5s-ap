# Sesiones de creación por rondas

> *English version: [multi-round-sessions.md](multi-round-sessions.md)*

> **Laboratorio.** Es una propuesta de diseño para C5S-AP y **todavía no forma parte de la especificación**. Las primeras implementaciones serán en Ixim Studio (asesor único) y en K'awex (Consejo de asesores). Cuando esté probada en el campo, se propondrá para la versión 1.1.
>
> **Versión 2.** Incorpora la auditoría independiente de cuatro modelos de IA: la sincronización entre la receta y el producto, la recuperación ante interrupciones, el reemplazo seguro, la apertura segura del producto y la palabra «finalizar».

## 1. La idea

Hoy una sesión C5S-AP es **de un tirón**: el usuario pide, el agente arma la receta con el asesor, construye el archivo y entrega. Si el usuario quiere cambios, empieza otra sesión desde cero.

Una **sesión por rondas** permite trabajar el mismo producto digital en varias vueltas:
1. el agente construye una primera versión;
2. la abre en el software principal para que el usuario la mire;
3. el usuario pide cambios con un mensaje claro;
4. el agente aplica esos cambios **sobre la misma receta** y vuelve a construir.

Así hasta que el usuario finaliza la sesión.

No depende de ninguna aplicación: sirve para un cuaderno de K'awex, un plano de Ixim o cualquier producto que construya un asesor C5S-AP.

## 2. El alcance, a propósito pequeño

- **Solo sesiones de creación:** el agente usa la skill para crear un producto nuevo en el software principal.
- **La receta es la única fuente de verdad.** Cada ronda modifica la receta y vuelve a construir el producto desde ella.
- **No hay traducción del producto a receta.** El asesor nunca lee un `.kawex` o un `.iximx` para reconstruir su receta.
- **No se monitorean los cambios a mano.** Al usuario se le pide no editar el producto entre rondas. Si lo hace, una sola comparación de huellas lo detecta (sección 6), y no se intenta combinar nada.

Fuera de alcance por ahora:
- editar un producto que ya existía antes de la sesión;
- reabrir una sesión finalizada;
- dos sesiones sobre el mismo producto a la vez.

Una sesión **interrumpida** (el agente se cerró o perdió el contexto) sí se retoma (sección 7), porque sigue abierta.

## 3. Los dos modos

Al empezar una sesión de creación, el agente ofrece dos modos. Es una sola pregunta, con dos opciones reales:

| Modo | Cómo funciona |
|---|---|
| **Ronda única** | Como hoy: se construye y se entrega. La sesión termina ahí. |
| **Rondas múltiples** | Se construye, se abre en el software y el agente se detiene a esperar cambios o el cierre de la sesión. |

- Si el usuario no elige, el agente usa **ronda única**.
- Si el usuario ya lo dijo en su pedido (por ejemplo, «vamos por partes»), el agente no pregunta.
- El modo de rondas múltiples solo se ofrece si el asesor declara `capabilities.rounds: true` (sección 10).

## 4. El archivo de sesión

En el modo de rondas múltiples, la receta deja de ser un archivo temporal del agente. **Se guarda junto al producto**, con un nombre fijo que incluye la extensión del producto, para que dos productos con el mismo nombre no compartan archivo:

```
<nombre del producto>.<extensión>.c5s-recipe.json
```

Por ejemplo, `ecuaciones_3d.kawex` va con `ecuaciones_3d.kawex.c5s-recipe.json`.

El archivo tiene **dos partes con responsabilidades distintas**:
- **`recipe`:** qué construir. Es la fuente de verdad, y solo el asesor dice si es válida.
- **`session`:** qué pasó, en qué orden y cuál fue el último resultado confirmado.

```json
{
  "c5s_recipe": "0.1",
  "app": {"name": "kawex-lead", "version": "2027.1.0", "mode": "council"},
  "session": {
    "id": "s-7f3c…",
    "created_at": "…", "updated_at": "…",
    "status": "open",
    "round": 3,
    "pending": null
  },
  "product": {"path": "ecuaciones_3d.kawex", "sha256": "a2e3…"},
  "recipe_sha256": "5d10…",
  "recipe": { "...": "la receta completa, con sus sellos si es un Consejo" },
  "rounds": [
    {"round": 2, "request": "agregar un ejemplo con un resorte", "changes": ["+ sección 3", "+ 2 celdas"], "recipe_sha256": "c81e…", "product_sha256": "9b40…"},
    {"round": 3, "request": "deslizador c de 0 a 1", "changes": ["calc: celda c"], "recipe_sha256": "5d10…", "product_sha256": "a2e3…"}
  ],
  "earlier_rounds": "Ronda 1: cuaderno de 5 secciones sobre ecuaciones paramétricas 3D."
}
```

**Estados de `session.status`:**

| Estado | Significado |
|---|---|
| `open` | La última ronda quedó confirmada y la sesión espera cambios. |
| `building` | Hay una ronda en curso, descrita en `session.pending` (sección 5). |
| `finalized` | El usuario cerró la sesión. No hay más rondas. |

**Reglas:**
1. **Lo escribe el agente.** El asesor nunca escribe fuera de `--out`.
   - El agente escribe siempre en un archivo temporal de la misma carpeta, comprueba que se puede leer y que cumple el esquema, y después lo reemplaza.
   - Si algo falla, el archivo anterior queda intacto.
2. **Las huellas las da el asesor, no el agente.**
   - `build` devuelve en su respuesta `data.sha256` y `data.bytes` del archivo que escribió, y el agente los copia tal cual a `product.sha256`.
   - Si el asesor puede calcularla, también devuelve la huella de la receta (`data.recipe_sha256`). Cada huella tiene nombre propio y se refiere a una sola cosa.
3. **`product.path` es relativo** a la carpeta del archivo de sesión. Lo normal es que sea solo el nombre del archivo.
4. **Formato versionado.**
   - `c5s_recipe` tiene un esquema JSON publicado en el repositorio.
   - El agente valida la estructura del archivo; el asesor valida la receta con `validate`.
   - Una estructura correcta nunca se toma como receta válida sin pasar por `validate`.
   - Una versión desconocida se rechaza.
5. **El historial es corto.**
   - `rounds` guarda **las últimas 5 rondas**, y las anteriores se resumen en una línea dentro de `earlier_rounds`.
   - `changes` lo produce el asesor cuando puede (sección 5). Si no, lo escribe el agente.
6. **Privacidad.**
   - Las solicitudes se guardan **resumidas**, sin copiar la conversación.
   - El archivo puede contener lo que el usuario escribió, y queda en su carpeta: conservarlo o borrarlo es decisión suya.
   - Se avisa de esto la primera vez que se crea el archivo.

## 5. Cómo transcurre una sesión de rondas múltiples

**Arranque**
- Antes de crear un producto, el agente busca en la carpeta de trabajo archivos `*.c5s-recipe.json` con estado `open` o `building`.
- Si encuentra uno, ofrece **retomarlo** (sección 7) o **finalizarlo** antes de empezar algo nuevo.

**Ronda 1**
1. El usuario pide el producto. El agente elige el modo (sección 3).
2. Trabaja como siempre con el asesor: `explain`, `can`, `try`, `validate`.
3. Ejecuta `build` **sin `--replace`**. Si ya existe un archivo con ese nombre (código 7), le pide al usuario otro nombre: nunca sobrescribe en la ronda 1.
4. Escribe el archivo de sesión con `status: open` y la huella que devolvió `build`.
5. Abre el producto (sección 8) y hace la parada (sección 9).

**Rondas siguientes**
1. El usuario cierra el software y escribe sus cambios.
2. **Si el pedido admite interpretaciones muy distintas** (por ejemplo, «mejora la gráfica»), el agente pregunta antes de tocar la receta, con opciones concretas.
3. El agente lee el archivo de sesión y comprueba que el producto existe y tiene la huella confirmada (secciones 6 y 7).
4. Aplica los cambios **sobre la receta existente**, sin rehacerla.
   - Si el asesor lo permite, `validate --previous <receta anterior>` devuelve en `data.changes` qué partes cambiaron. Así, el resumen de la ronda lo escribe el asesor, no el agente.
   - Si el agente dice «cambié una celda» y el asesor dice «cambiaron cinco secciones», el visor de sesión lo deja a la vista.
5. **En un Consejo:**
   - el líder vuelve a validar las partes `stale` **y todas las que dependen de ellas**;
   - `build` se rechaza mientras quede una sola parte `stale` o inválida (como ya exige el Consejo 0.2.1).
6. **Antes de construir, marca la ronda como pendiente:** `status: building` y `pending` con el número de ronda, la receta nueva y su huella. La última ronda confirmada sigue guardada.
7. Ejecuta `build --replace --expect <huella confirmada>` (sección 6).
8. **Si `build` sale bien,** confirma la ronda en un solo reemplazo atómico:
   - la receta nueva;
   - `product.sha256` con la huella que devolvió `build`;
   - la ronda agregada a `rounds`;
   - `pending: null`;
   - `status: open`.
9. Abre el producto y hace la parada.

**Si algo falla a mitad de ronda**
- Si `validate` falla, el agente corrige la receta en memoria. El archivo de sesión no cambia.
- Si falla dos veces seguidas por el mismo motivo, vuelve a la última receta confirmada y le pide aclaración al usuario.
- Si `build` falla, el producto anterior queda intacto (sección 6), la ronda no se registra, `pending` se borra y el agente explica qué pasó.

## 6. Reemplazar sin perder trabajo

Cada ronda reemplaza el producto con `build --replace --expect <sha256>`. Para declarar `rounds: true`, el asesor debe:

1. **Comprobar la huella dentro del propio asesor**, justo antes de escribir, con el archivo abierto en modo exclusivo mientras compara y reemplaza, para que nadie lo cambie en medio.
2. **Escribir primero un temporal en la misma carpeta** y reemplazar el original de forma atómica. Si el reemplazo falla, el original queda intacto y el temporal se borra.
3. **Reintentar unas pocas veces** (por ejemplo, 3 veces cada 150 ms) si el archivo está bloqueado un instante: una sincronización de OneDrive, un antivirus.

**Respuestas posibles:**

| Situación | Salida | Lo que hace el agente |
|---|---|---|
| El archivo existe y la huella coincide | 0, con `data.sha256` nueva | Confirma la ronda |
| El archivo existe y la huella **no** coincide | 7 · `C5S-RND-001` | Ofrece dos opciones (abajo) |
| El archivo **no existe** (borrado, movido, renombrado) | 7 · `C5S-RND-002` | Pregunta dónde está, o lo recrea (abajo) |
| El archivo sigue **bloqueado** después de los reintentos | 6 | Pide cerrar el software y reintenta |
| No se puede escribir el temporal | 6 | Explica el problema del entorno |

La garantía de la 1.0 («si `validate` pasa, `build` funciona») cubre la receta, no lo que pase con los archivos en el disco. Los conflictos de archivo se responden con los códigos 7 y 6.

**Ante `C5S-RND-001`** (el archivo cambió fuera de la sesión), el agente muestra la ruta y la fecha del archivo actual y ofrece:
1. **Seguir desde la receta.**
   - Antes, **el agente** copia el archivo actual a `<nombre>.manual-<AAAAMMDD-HHMMSS>.<extensión>`.
   - Después reintenta con la huella actual.
   - El cierre de la sesión menciona dónde quedó esa copia.
2. **Terminar aquí.** Se finaliza la sesión y el archivo queda como lo dejó el usuario.

**Ante `C5S-RND-002`** (el archivo no está), el agente pregunta: «No encuentro el archivo. ¿Lo moviste o le cambiaste el nombre?»:
- **Si el usuario da la nueva ruta,** el agente comprueba la huella y, si coincide, actualiza `product.path` y sigue.
- **Si no,** ofrece recrearlo desde la receta, con `build` sin `--replace`, o finalizar.

## 7. Retomar una sesión interrumpida

El agente puede cerrarse o perder el contexto a mitad de una sesión. Todo lo necesario para seguir está en el archivo de sesión, así que **el agente no depende del historial del chat**: no inventa nada que no esté ahí.

**Comprobaciones, en orden:**
1. **El archivo de sesión** existe, se puede leer, cumple el esquema y su versión se conoce. Si no, el agente no construye: ofrece finalizar (el producto queda como está) o empezar una sesión nueva, avisando que la receta anterior se pierde.
2. **La sesión** no está finalizada.
3. **El producto** existe. Si no, se sigue lo de `C5S-RND-002` (sección 6).
4. **La huella** del producto se compara según el estado:

| Estado | Huella del producto | Qué significa | Qué hace el agente |
|---|---|---|---|
| `open` | igual a la confirmada | Todo en orden | Sigue con la siguiente ronda |
| `open` | distinta | Cambio a mano | Lo de `C5S-RND-001` |
| `building` | igual a la confirmada | La ronda pendiente no llegó a construirse | Borra `pending` y la repite |
| `building` | distinta | O la ronda pendiente se construyó y no se confirmó, o hubo un cambio a mano | La comprobación de abajo |

**La ronda que se construyó pero no se confirmó.** Es el caso más delicado: el agente se cerró justo después de un `build` exitoso, antes de actualizar el archivo de sesión. No es un cambio a mano, es una ronda a medias, y se distingue sin que el asesor recuerde nada:
- El agente construye la receta pendiente en una carpeta temporal (`build --out <temporal>`) y compara la huella con la del producto.
- **Si coinciden,** la ronda pendiente sí se construyó: el agente la confirma.
- **Si no coinciden,** se trata como un cambio a mano (`C5S-RND-001`).

Para esto, el `build` debe ser **determinista**: la misma receta produce los mismos bytes. Es otro requisito para declarar `rounds: true` (sección 10). Ixim Studio y K'awex ya lo cumplen.

Una sesión que el usuario abandona (deja de contestar, cierra todo) **queda `open`**: el silencio nunca se interpreta como «finalizar». La próxima vez que trabaje en esa carpeta, el agente ofrece retomarla o finalizarla.

## 8. Abrir el producto en el software principal

El asesor no abre ventanas (regla de la 1.0). Quien abre el producto es **el agente**, con una orden que el asesor le declara.

En `hello`, el asesor dice cómo se abre un producto **en la computadora donde está instalado**. Como el asesor es local, conoce su sistema operativo, y no hace falta una lista por plataforma:

```json
"open": {"command": ["C:\\Program Files\\K'awex\\K'awex.exe", "{path}"], "label": "K'awex"}
```

**Reglas para el agente:**
1. `command` debe ser una lista no vacía de textos con **exactamente un** elemento `"{path}"`. Si no lo es, el agente no la usa.
2. `{path}` se sustituye por la **ruta absoluta** del producto, como **un solo argumento**. Nunca se concatena en un texto.
3. Se ejecuta **sin intérprete de comandos** (sin `cmd /c`, sin `sh -c`).
4. Se ejecuta **desacoplado**: el agente lanza el programa y sigue, sin esperar a que se cierre. Si esperara, su terminal quedaría bloqueada mientras el software está abierto, y el usuario no podría escribirle.
5. Si no hay `open`, o el agente no puede ejecutar programas, o la orden falla, le dice al usuario cómo abrirlo, con los nombres de `user_terms` (por ejemplo, «Archivo → Abrir…») y la ruta del producto.
6. **El mensaje de la parada dice lo que de verdad pasó:** «Abrí…» solo si se abrió, y si no, «Ábrelo desde…».

## 9. La parada y el cierre

**El mensaje de la parada,** siempre con la misma estructura, en el idioma del usuario y con los nombres reales de la interfaz:

> **Ronda 2 lista.** Abrí *Ecuaciones paramétricas en 3D* en K'awex para que la revises.
>
> Esta ronda agregó una sección con un resorte y dos celdas nuevas.
>
> - **Mírala, pero no la cambies a mano:** la próxima ronda se construye desde la receta, y los cambios hechos a mano se perderían.
> - **¿Quieres cambios?** Cierra K'awex y escríbeme qué cambiar, con el mayor detalle posible. Por ejemplo: «en la sección 2, que el deslizador vaya de 0 a 1». Si tu pedido se puede entender de varias formas, te preguntaré antes de cambiar nada.
> - **¿Te gusta como quedó?** Escribe **finalizar** y cierro la sesión.

**Cómo se reconoce el cierre:**

| El usuario escribe | El agente |
|---|---|
| Solo la palabra de cierre (`finalizar`, `finalizar sesión`, `finish`, `finalizar.`) | Finaliza la sesión |
| Un mensaje corto que suena a cierre («listo», «ya está», «así está bien») | Pregunta: «¿Finalizo la sesión?» |
| La palabra dentro de un pedido («finaliza la sección 2 con un resumen») | Lo trata como un pedido normal |

La lista de palabras por idioma vive en la skill, no en el protocolo.

**Al finalizar:**
- no se construye nada más;
- `status` pasa a `finalized`;
- el agente entrega el cierre habitual: qué se hizo, qué queda para terminar en el software (con sus rutas) y, si existe, dónde quedó la copia de respaldo de un cambio a mano;
- el visor de sesión deja de monitorear.

**El límite de rondas** es una política de la skill, no del protocolo:
- a partir de la **ronda 8**, o antes si el contexto del agente se acerca a su límite, el agente sugiere finalizar;
- no lo bloquea.

El motivo no es solo el tamaño del contexto: después de muchas rondas, los cambios parciales del agente tienden a desviarse. Y como el producto es un **punto de partida**, lo natural después de finalizar es terminarlo en el software.

## 10. Lo que cambia en el protocolo (propuesta para la 1.1)

| Pieza | Cambio |
|---|---|
| `hello` | Declara `capabilities.rounds: true` y, opcionalmente, `data.open` (sección 8). |
| `build` | Acepta `--replace --expect <sha256>` (sección 6). Siempre devuelve `data.sha256` y `data.bytes` del archivo escrito. |
| `validate` | Opcional: `--previous <receta>` devuelve `data.changes`. |
| Códigos | `C5S-RND-001` (la huella no coincide) y `C5S-RND-002` (el archivo no existe), los dos con código de salida 7. |
| Archivo de sesión | Formato `c5s_recipe` 0.1 (sección 4), con su esquema JSON y un ejemplo en el repositorio. |
| Skills (guía) | La pregunta del modo, el arranque, el ciclo de rondas, la parada, el cierre y la recuperación. |
| Visor de sesión | Una sesión puede tener varias rondas; cada ronda es un bloque, y el monitoreo termina al finalizar. |
| Sesiones sintéticas | Una sesión por rondas genera ejemplos de **cambios sobre un trabajo existente**, que valen más para entrenar que las sesiones de un tirón. |

**Requisitos para declarar `rounds: true`:**
1. `--replace --expect` con la comprobación y el reemplazo de la sección 6: modo exclusivo, temporal en la misma carpeta, reemplazo atómico, original intacto si algo falla y reintentos cortos.
2. Los códigos `C5S-RND-001` y `C5S-RND-002`.
3. `data.sha256` en cada `build` exitoso.
4. **`build` determinista:** la misma receta produce los mismos bytes.

Nada de esto cambia la 1.0: un asesor que no declara `rounds` funciona exactamente igual, y el agente usa ronda única.

## 11. Preguntas abiertas

1. **Reabrir una sesión finalizada** para seguir trabajando el mismo producto. Hoy está fuera de alcance. El archivo de sesión ya tiene lo necesario, pero haría falta decidir cómo se comprueba que el producto no cambió desde el cierre.
2. **¿Debe `data.changes` tener un formato común,** o cada asesor describe sus cambios como quiera?
3. **¿Debe el software principal recargar solo el producto si sigue abierto,** en vez de pedir que se cierre? Sería una mejora de cada aplicación, no del protocolo, y no para la 1.1: hay que resolver antes qué pasa con los cambios sin guardar y con un archivo que se reemplaza mientras la aplicación lo lee.
4. **¿Cómo se comporta con dos agentes** sobre la misma carpeta a la vez? Hoy está fuera de alcance. El modo exclusivo de la sección 6 evita que se pisen, pero no los coordina.

## 12. Prueba de campo

**A · Funcional**
1. **K'awex,** el cuaderno de ecuaciones paramétricas 3D:
   - crear;
   - agregar un ejemplo;
   - cambiar el rango de un deslizador;
   - finalizar.
2. **Ixim,** un plano:
   - crear;
   - agregar una tabla relacionada;
   - cambiar una distribución;
   - finalizar.
3. **Seis rondas seguidas,** para comprobar que `rounds` no pasa de 5 entradas y que en la ronda 8 aparece la sugerencia de finalizar.

**B · Integridad**

| Acción entre rondas | Resultado esperado |
|---|---|
| Cambiar el producto a mano | `C5S-RND-001`, la copia de respaldo y nada perdido |
| Borrar o renombrar el producto | `C5S-RND-002`; con la nueva ruta, sigue |
| Borrar o corromper el archivo de sesión | No construye; ofrece finalizar o empezar de nuevo |
| Dos productos con el mismo nombre y distinta extensión | Cada uno con su archivo de sesión |
| Dejar el software abierto | Reintentos y luego código 6, con el original intacto |
| Pedir con «finaliza la sección 2…» | Se aplica como cambio; la sesión no se cierra |
| Escribir «listo» | El agente pregunta antes de cerrar |

**C · Interrupciones**

| El agente se cierra… | Resultado esperado |
|---|---|
| …después de `validate` | El producto no cambia |
| …durante `build` | El producto anterior queda íntegro |
| **…después de `build` y antes de confirmar** | **Se reconoce la ronda pendiente y se confirma, sin tratarla como cambio a mano** |
| …después de confirmar, antes de abrir | La ronda queda confirmada |
| …y se abre una conversación nueva | Ofrece retomar y no inventa nada que no esté en el archivo de sesión |

**D · Consejo**
- Cambiar una parte de la que dependen otras dos: las tres se vuelven a validar.
- Intentar construir con una parte `stale`: `build` lo rechaza.

**En cada ronda se mide:**
- tokens;
- tiempo;
- cuántas partes se volvieron a validar;
- si el agente modificó la receta o la reescribió (comparando con `data.changes`).
