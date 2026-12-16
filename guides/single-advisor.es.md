# Guía del Asesor único: implementa C5S-AP en tu software

> *English version: [single-advisor.md](single-advisor.md)*

**Empieza aquí.** Este es el camino principal para adoptar C5S-AP: una aplicación, un asesor. Puedes seguirla de principio a fin tú o un agente de IA que trabaje para ti. La guía no es normativa: las reglas están en la [especificación C5S-AP 1.0](../spec/c5s-ap-1.0.es.md), y cada paso señala la sección que aplica. Si la guía y la especificación no coinciden, manda la especificación.

Si tu software es una suite de módulos independientes con reglas propias, lee primero esta guía y luego la [guía del Consejo de asesores](council.es.md).

## ¿C5S-AP le sirve a mi software?

- **Encaja de lleno:** software que crea o valida borradores, proyectos, planes o configuraciones con reglas que puede comprobar. Todo el ciclo (borrador, `validate`, `build`, pulir en la interfaz) encaja tal cual.
- **La prueba rápida:** ¿tu software guarda un archivo de proyecto o de configuración que el usuario vuelve a abrir? Entonces encaja todo el ciclo, aunque el editor sea de arrastrar y soltar.
- **Encaja en parte:** editores en vivo con contenido pesado y sin archivo de proyecto guardado, o sistemas sobre una base de datos viva. Usa el núcleo del protocolo (`explain`, `can`, `user_terms`, y `validate` sobre una fachada, una descripción pequeña del cambio que se comprueba con las mismas reglas) sin forzar todo el ciclo.
- **Lo que C5S-AP no intenta ser:** estado de sesión en vivo, demonios obligatorios, deshacer y rehacer, edición interactiva en tiempo real, cuentas en la nube ni telemetría ([sección 15.5](../spec/c5s-ap-1.0.es.md#155-fuera-del-alcance-de-10)).

## Paso 1. Analiza la aplicación

Escribe las respuestas antes de programar; todos los pasos siguientes las usan.

1. **¿Qué produce?** El resultado final y quién lo produce: la interfaz o un ejecutor, nunca el asesor ([sección 1](../spec/c5s-ap-1.0.es.md#1-roles)).
2. **¿Cuál es su borrador?** Lo que el usuario abre y pule: un proyecto, un plan, un plano, una receta o una configuración. Si la aplicación ya guarda uno, ese es el mejor candidato, porque la interfaz lo abre sin conversión.
3. **¿Qué reglas puede comprobar sin la interfaz?** Haz la lista de las validaciones que viven en el motor o en el modelo de datos. Serán `validate`, los códigos de error y las `rules` de cada ficha. Una regla que solo vive en el código de un cuadro de diálogo tiene que pasar a un lugar desde donde el asesor también la llame, porque `validate` usa el mismo validador que la interfaz ([sección 6.5](../spec/c5s-ap-1.0.es.md#65-la-garantía-de-validate)).
4. **¿De dónde salen los textos de la interfaz?** Busca los archivos de idioma. Genera de ellos `user_terms` y el `ui.where` de cada ficha, para que el agente cite exactamente lo que el usuario ve ([sección 4.4](../spec/c5s-ap-1.0.es.md#44-user_terms)).
5. **¿Qué no debe revelar nunca?** Escribe ya la lista de lo prohibido ([sección 9](../spec/c5s-ap-1.0.es.md#9-confidencialidad-qué-puede-decir-un-asesor)). La prueba de confidencialidad la usa desde la primera compilación.

## Paso 2. Diseña el borrador y su versión

- Un formato de texto que el agente pueda escribir y leer, con su versión declarada en `hello.data.draft` ([sección 14](../spec/c5s-ap-1.0.es.md#14-versionado)).
- Usa los nombres que escribe el usuario (tablas, campos, pasos), nunca identificadores internos. Por qué: los errores señalan el borrador con rutas hechas de esos nombres ([sección 5.1](../spec/c5s-ap-1.0.es.md#51-el-objeto-de-error)).
- Prefiere valores explícitos, con los valores por defecto documentados en las fichas. Por qué: lo que no está en el borrador no se puede validar ni el usuario lo puede cambiar después.
- Sube la versión cuando un campo existente cambia de sentido, y deja la anterior aceptada (y obsoleta) un tiempo. Por qué: un agente puede seguir escribiendo el formato que aprendió en una sesión anterior.
- Enséñalo con `draft format` y `draft example` ([sección 6.6](../spec/c5s-ap-1.0.es.md#66-contratos-de-las-órdenes)).

## Paso 3. Implementa las órdenes, primero el nivel Básico

Parte del [asesor mínimo](../examples/minimal-advisor/), llega a **Básico** (Core), pasa la prueba de contrato (paso 9) y solo entonces ve por **Completo** (Full) ([sección 15.1](../spec/c5s-ap-1.0.es.md#151-niveles-de-conformidad)). Lo que devuelve cada orden está en la [sección 6.1](../spec/c5s-ap-1.0.es.md#61-órdenes-generales); la tabla recoge los errores típicos.

| Nivel | Orden | Errores típicos |
|---|---|---|
| Básico | `hello` | Cargar el motor para responder; devolver todos los textos de la interfaz en vez de los términos que usa el asesor |
| Opcional | `about` | Ofrecerlo sin que lo pidan si se implementa ([sección 16](../spec/c5s-ap-1.0.es.md#16-cuando-el-usuario-pregunta-cómo-funciona-esto)) |
| Básico | `guide` | Dejar reglas de método en la skill en vez de aquí; olvidar `--user-lang` en cada llamada |
| Básico | `capabilities` | Temas con nombres de módulos internos en vez de áreas de la interfaz |
| Básico | `explain` | Ejemplos escritos a mano que nunca corrieron; `rules` que describen mecanismos ([sección 7](../spec/c5s-ap-1.0.es.md#7-la-ficha-explain)) |
| Completo | `search` | Listas largas de resultados; entender solo intenciones en inglés |
| Completo | `can` | Un «sí» sin nada que lo respalde; un «no» sin `alternative` |
| Completo | `try`, `validate` | Detenerse en el primer problema; un validador distinto del de la interfaz |
| Completo | `build`, `sample` | Tratar `--out` como nombre de archivo; dejar archivos a medias al fallar |
| Completo | `draft format`, `draft example` | Ejemplos en una versión vieja del borrador |

**Fichas verificadas al compilar.** Al compilar la aplicación, pasa cada ejemplo de ficha por el motor real, guarda su `result_excerpt`, pon `verified: true` solo si pasó y haz fallar la compilación si no. Por qué: la sección 7 exige ejemplos verificados, y prepararlos al compilar mantiene rápido a `explain` (paso 5).

**`can` nunca dice «sí» sin un ejemplo verificado.** Respalda cada `yes` con un ejemplo de ficha o un ejemplo de borrador que pasó `validate`; si no lo hay, responde `partial` o `no` con una `alternative`. Por qué: el agente toma el «sí» como una promesa y construye sobre él.

**`validate` cumple su garantía.** Lo que acepta, `build` y `sample` lo construyen ([sección 6.5](../spec/c5s-ap-1.0.es.md#65-la-garantía-de-validate)). Añade pruebas basadas en propiedades con borradores al azar. Por qué: si `build` rechaza lo que `validate` aceptó, el agente da vueltas o se rinde.

**Las órdenes que escriben** reciben `--out <carpeta>` y `--overwrite`, y salen con el código 7 cuando sobrescribirían ([sección 6.4](../spec/c5s-ap-1.0.es.md#64-órdenes-que-escriben)). Por qué: el agente le pregunta al usuario antes de reemplazar algo.

**Software que no produce datos.** Algunas palabras de la especificación vienen de su primer adoptante, que construye datasets: «un <cosa> de X» (sección 13), el ensayo de generación de `validate` (sección 6.5) y `sample`. Léelas para tu resultado: «un <cosa> de X» es «un horario para séptimo grado», «un informe de ventas», lo que haga tu software; el ensayo y la muestra son la unidad real más pequeña de tu resultado (un día de un horario, una página, una corrida del solver sobre un grupo). Lo que importa es la garantía: lo que `validate` acepta, `build` lo construye. `build` escribe el archivo de proyecto que el usuario abre en la interfaz; no tiene que correr todo tu solver. Si el borrador no tiene solución (un horario imposible, por ejemplo), dilo en `validate` con un diagnóstico y una sugerencia concreta, o deja la solución a la interfaz y dilo en el cierre.

**Datos reales.** La regla de la envoltura sobre los datos reales del usuario (sección 13) es para aplicaciones hechas para contenido ficticio. Si tu software trabaja con datos reales por naturaleza (un horario tiene docentes reales), deja esa regla fuera de tu envoltura y diles a tus usuarios que el agente ve lo que maneja.

**Una sugerencia concreta en cada error:** «Use one of: Clothing, Home, Toys», no «Invalid value» ([sección 5.1](../spec/c5s-ap-1.0.es.md#51-el-objeto-de-error)). Por qué: el agente corrige el borrador solo con la sugerencia; una vaga cuesta una vuelta más o una corrección inventada.

**`user_terms` en el idioma de la interfaz que ve el usuario** ([sección 8](../spec/c5s-ap-1.0.es.md#8-idiomas)). Acepta el opcional `--ui-lang`; sin él, el asesor puede leer el idioma configurado en su propia aplicación instalada, y si no, usa `--user-lang`. Informa `hello.data.ui_lang` con `requested`, `used` y `source`, y añade `C5S-LANG-003` cuando falta el idioma de interfaz pedido. Por qué: el usuario busca los botones en su pantalla, no en el idioma de la conversación. Ejemplo: el asesor de Ixim Studio acepta `--ui-lang` y, sin él, lee el idioma puesto en la configuración del propio Ixim Studio; un usuario que habla en español pero tiene Studio en inglés recibe los nombres de los botones en inglés («Add Field»).

**Una muestra que el agente revisa sin código.** Dale a `sample` opciones propias para devolver una sola tabla o algunas columnas, por ejemplo `sample --table <tabla> --fields a,b` ([sección 15.3](../spec/c5s-ap-1.0.es.md#153-prefijos-y-extensiones)). Por qué: el agente revisa la muestra con el asesor en vez de escribir su propio código para leer archivos.

## Paso 4. El principio y la regla de oro

La skill lleva solo cómo llegar al asesor y la regla de oro; el método vive en `guide` ([sección 13](../spec/c5s-ap-1.0.es.md#13-envolturas-por-agente) y [sección 6.6](../spec/c5s-ap-1.0.es.md#66-contratos-de-las-órdenes)). Dos cosas ya son norma en 1.0: nada entra en el resultado si el asesor no lo confirmó ([sección 1](../spec/c5s-ap-1.0.es.md#1-roles), regla 4), y el resultado final sale de la interfaz o del ejecutor (regla 9). Lo demás es nuestra recomendación para `guide`, con su razón:

- **El borrador se hace con el asesor y se termina en la interfaz.** Por qué: el asesor hace la parte pesada y comprobable; el gusto del usuario y las revisiones finales pertenecen a la pantalla que conoce.
- **El agente trabaja con la aplicación y nunca la reemplaza con programas propios:** ni para crear los datos o el borrador, ni para leerlos, revisarlos o retocarlos. Por qué: su propio código se salta la validación, no se puede pulir en la interfaz y supone comportamientos que la versión instalada quizá no tiene.
- **Edita el borrador con las herramientas de edición de archivos del agente,** nunca desde la consola con `sed`, `echo` o heredocs. Por qué: las consolas entrecomillan y recodifican el texto ([sección 3.3](../spec/c5s-ap-1.0.es.md#33-codificación)) y dañan en silencio los valores que no son ASCII.
- **Primero construye, después pregunta.** Llega a un borrador válido con buenos valores por defecto y luego pregunta solo lo que vuelve como `ask_user` ([sección 4.2](../spec/c5s-ap-1.0.es.md#42-ask_user)), en un solo mensaje. Por qué: el usuario responde mejor frente a algo concreto, y muchas preguntas desaparecen.
- **Prueba antes de decir que algo no se puede:** `search`, `explain` y un borrador de prueba pequeño con `validate`. Por qué: lo que el agente recuerda del software es más viejo que la versión instalada.
- **Cierra con tres cosas:** lo que se hizo; lo que queda por terminar en la interfaz, con su ruta allí citada con `user_terms`; y las decisiones que tomó el agente, para que el usuario pueda cambiarlas.

## Paso 5. Rendimiento

- Deja el motor pesado fuera de las órdenes de consulta (`hello`, `about`, `guide`, `capabilities`, `explain`, `search`, `can`): responden con datos preparados al compilar. Solo cargan el motor las órdenes que prueban o construyen. Por qué: el agente llama muchas veces en cada sesión.
- Mide el p95 de `hello` y `explain`, en caliente, sobre el ejecutable empaquetado ([sección 3.1](../spec/c5s-ap-1.0.es.md#31-línea-de-comandos-obligatorio)). La prueba de contrato lo informa y avisa por encima de 300 ms.

## Paso 6. Empaqueta el asesor

- Un ejecutable de consola sin ventanas ([sección 3.1](../spec/c5s-ap-1.0.es.md#31-línea-de-comandos-obligatorio)), instalado con la aplicación y con su misma versión. Por qué: responde por lo que está instalado ([sección 2](../spec/c5s-ap-1.0.es.md#2-principios), principio 1).
- Ponlo junto a la aplicación. La skill lo encuentra por esa ruta de instalación conocida, o el instalador escribe la ruta en la skill (paso 8). No lo agregues al PATH. Por qué: los agentes que ya están abiertos solo ven los cambios del PATH al reiniciar, otra versión que esté antes en el PATH podría responder, y el usuario no pidió cambiar su sistema.
- Si ofreces MCP, es el mismo ejecutable con `mcp` ([sección 3.2](../spec/c5s-ap-1.0.es.md#32-mcp-recomendado)), o puedes envolver cualquier asesor CLI al instante con el puente genérico de [examples/mcp-bridge/](../examples/mcp-bridge/).

## Paso 7. La skill de cada agente

Copia de [templates/](../templates/) y adapta; no escribas la skill desde cero. Su `description` nombra la aplicación y C5S-AP, y dice cuándo activarse ([sección 13](../spec/c5s-ap-1.0.es.md#13-envolturas-por-agente)). La versión de la skill va en `metadata`.

| Agente | Skill global | Skill del proyecto | Encabezado | Ruta del asesor en Windows | Particularidades | Documentación |
|---|---|---|---|---|---|---|
| Claude Code | `~/.claude/skills/<nombre>/SKILL.md` | `.claude/skills/<nombre>/SKILL.md` | `name`, `description`, `license`, `metadata.version`. Sin `allowed-tools` | bash: `"$LOCALAPPDATA/<ruta>/<asesor>.exe"`; PowerShell: como Codex | Una skill personal con el mismo nombre oculta la del proyecto | [Skills](https://code.claude.com/docs/en/skills) (verifícalo antes de implementar) |
| Codex | `~/.agents/skills/<nombre>/SKILL.md` (no en `.codex`) | `.agents/skills/<nombre>/SKILL.md` | Igual que Claude Code | `& "$env:LOCALAPPDATA\<ruta>\<asesor>.exe" hello --user-lang es` | Su sandbox limita dónde puede escribir el asesor: pon `--out` dentro del proyecto | [Build skills](https://learn.chatgpt.com/docs/build-skills) (verifícalo antes de implementar) |
| Antigravity | `~/.gemini/config/skills/<nombre>/SKILL.md` | `.agents/skills/<nombre>/SKILL.md`, como Codex | Igual que Claude Code | Como Codex | La carpeta del proyecto es la misma de Codex, así que un archivo sirve a los dos | [Skills](https://antigravity.google/docs/skills.md) (verifícalo antes de implementar) |
| Genérico | Depende del agente | `AGENTS.md` con un bloque entre marcadores ([plantilla](../templates/AGENTS.md)), o MCP ([plantilla](../templates/mcp.json)) | Ninguno | La forma de la consola que usa el agente | Agentes que leen instrucciones del proyecto o MCP | [Sección 13](../spec/c5s-ap-1.0.es.md#13-envolturas-por-agente) |

- **Encabezado:** deja fuera `allowed-tools` y cualquier campo que conceda permisos. Por qué: el usuario, no la skill, decide qué puede ejecutar el agente.
- **Rutas en Windows:** PowerShell no expande `%LOCALAPPDATA%` (esa es sintaxis de `cmd`). Usa `$env:LOCALAPPDATA`, y el operador de llamada `&` para ejecutar una ruta entre comillas. Prueba la línea en la consola que de verdad usa el agente.
- **Sombra:** una skill personal con el mismo nombre puede ocultar la del proyecto. Usa un nombre distintivo, y quita las skills personales cuando evalúes (paso 9).
- Los agentes cambian sus carpetas y formatos: revisa su documentación oficial antes de implementar.
- **Asistente embebido dentro de la aplicación:** si la mayoría de tus usuarios trabaja solo en la interfaz gráfica y nunca instala agentes de consola, tu aplicación igualmente puede usar C5S-AP: un panel de asistente embebido (conectado a la API configurada por el cliente o a un modelo local) actúa como el Intérprete ([sección 1](../spec/c5s-ap-1.0.es.md#1-roles)) llamando exactamente al mismo binario asesor, manteniendo una sola fuente de verdad para ambos canales.

Si no puedes abrir esas páginas (sin acceso a la web), usa las rutas de la tabla y dile a tu usuario que no están verificadas para las versiones de agente que tiene.

## Paso 8. Ofrece un instalador dentro de la aplicación («Conecta tu IA»)

Es una recomendación, no parte del protocolo. Por qué: la mayoría de los usuarios no sabe dónde van las skills, y la aplicación sabe dónde está su asesor.

- **Un cuadro con una fila por agente:** Claude Code, Codex, Antigravity y Personalizado.
- **Detecta sin ejecutar nada:** busca las carpetas de cada agente y sus programas en el PATH. Muestra «Detectado (probable)» cuando solo existe una carpeta. Por qué: arrancar un agente puede abrir una sesión, pedir que inicies sesión o tardar.
- **«Ver la skill…»** muestra el texto y su diferencia con la instalada.
- **Instalar, Actualizar y Quitar,** siempre con copia de respaldo, sin tocar nunca otros archivos ni otras skills.
- **Versiones y huellas:** cada cambio del texto de la skill cambia su versión, y el instalador reconoce las huellas (hashes) de todas las versiones que publicó. Por qué: si no, una skill oficial vieja parece «cambiada a mano» y no se puede actualizar. Ejemplo: Ixim Studio guarda un número de revisión en la skill y la lista de huellas de sus versiones publicadas para su botón «Actualizar».
- **«Reemplazar…»** con confirmación, solo cuando la skill instalada de verdad se cambió a mano.
- **«Personalizado»:** el usuario elige el formato (skill genérica, skill de Claude Code, `AGENTS.md` con un bloque entre marcadores, o una configuración MCP solo para copiar), el estilo de ruta y la carpeta.
- **Pruebas automáticas solo con carpetas falsas,** nunca con la configuración real de agentes del desarrollador. Por qué: una prueba equivocada puede borrar skills reales.

## Paso 9. Comprueba

- **Prueba de contrato** ([contract-test/](../contract-test/README.md)): córrela con `subprocess_runner` sobre el ejecutable empaquetado, no sobre tus fuentes, y en Completo con un borrador sembrado y uno que debe fallar. Por qué: el agente recibe los bytes y el tiempo de arranque reales del ejecutable. Corrige cada problema y lee los avisos (tamaño, p95). Añade tus propias pruebas ([sección 12](../spec/c5s-ap-1.0.es.md#12-conformidad-cómo-se-sabe-que-una-aplicación-cumple)).
- **Evaluación** con un banco de pedidos (positivos, negativos y ambiguos) en un entorno aislado: un perfil de agente limpio, sin skills personales, solo con la tuya instalada. Por qué: las skills y memorias personales cambian lo que se activa. El [anexo A](../spec/c5s-ap-1.0.es.md#anexo-a-evaluación-con-agentes-reales) fija los mínimos de una evaluación publicada. Mide al menos:

| Métrica | Pasa cuando |
|---|---|
| Activación | La skill se activa con los pedidos positivos y calla con los negativos |
| Borradores válidos | El borrador pasa `validate` y abre en la interfaz |
| Sin programas propios | El agente no escribió código para crear, leer, revisar ni retocar los datos o el borrador |
| Preguntas al usuario | Pocas, con opciones reales, solo lo que no tenía un buen valor por defecto |
| `user_terms` | Los nombres de la interfaz coinciden con el idioma de la pantalla del usuario |
| Cierre | Dice qué queda por terminar en la interfaz, con su ruta |

## Paso 10. Agrégate a ADOPTERS.md

Abre un pull request con una fila en [ADOPTERS.md](../ADOPTERS.md), después de comprobar que tu prefijo de errores está libre.

## Herramientas opcionales para desarrolladores

Está en preparación un formato de registro para seguir las sesiones (la extensión `trace`).

## Lista final

Recórrela e informa a tu usuario cada punto como hecho, no hecho o no aplica.

- [ ] El análisis está escrito: resultado, borrador, reglas comprobables, archivos de idioma, lista de lo prohibido.
- [ ] El borrador tiene una versión declarada en `hello.data.draft`.
- [ ] Básico pasa la prueba de contrato; luego Completo la pasa, si se declara.
- [ ] Cada ejemplo de ficha se verifica al compilar con el motor real.
- [ ] `can` responde «sí» solo con un ejemplo verificado; cada «no» trae alternativa.
- [ ] Lo que `validate` acepta, `build` y `sample` lo construyen.
- [ ] Las órdenes que escriben usan `--out` y `--overwrite`, y salen con 7 en vez de sobrescribir.
- [ ] Cada error tiene un código específico, su causa y una sugerencia concreta.
- [ ] `user_terms` siguen el idioma de la interfaz (`--ui-lang`, la configuración de la aplicación y luego `--user-lang`).
- [ ] El agente puede revisar una muestra con el asesor, sin código propio.
- [ ] `guide` lleva el método: primero el asesor, al final la interfaz, sin programas propios, herramientas de edición de archivos, primero construir, probar antes de decir «no», el cierre en tres partes.
- [ ] Las órdenes de consulta no cargan el motor; el p95 de `hello` y `explain` está medido.
- [ ] El asesor es un ejecutable de consola sin ventanas instalado junto a la aplicación, no en el PATH.
- [ ] La skill sale de `templates/`, con `name`, `description`, `license` y `metadata.version`, y sin campos de permisos.
- [ ] La skill está en las carpetas correctas de cada agente, comprobadas con su documentación actual.
- [ ] Opcional: el instalador dentro de la aplicación, con respaldos, huellas de versiones y pruebas en carpetas falsas.
- [ ] La prueba de confidencialidad pasa.
- [ ] La evaluación corrió en un entorno aislado y sus métricas están informadas.
- [ ] La aplicación está en ADOPTERS.md.
