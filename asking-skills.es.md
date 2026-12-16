# Skills que preguntan: una asesoría entre el usuario, el agente de IA y el software

**Autor:** Wilfredo Barrios · Coding5s, Guatemala
**Versión:** 1.0 · 16 de diciembre de 2026
**Licencia:** CC BY 4.0
**Protocolo de referencia:** C5S-AP (*Coding5s Advisory Protocol*), abierto para cualquier software
**Especificación:** https://github.com/WilfredoBarrios/c5s-ap

> *English version: [asking-skills.md](asking-skills.md)*

---

## Resumen

Hoy los agentes de IA trabajan con aplicaciones de escritorio y de línea de comandos a través de *skills*: paquetes de instrucciones que les enseñan a usar una herramienta. La forma habitual es un manual: la skill carga en la memoria del agente todo lo que la aplicación sabe hacer.

Este documento propone otro patrón, **las skills que preguntan**:
- la skill no enseña la aplicación, **enseña a preguntarle a la aplicación**;
- además **ayuda al usuario a pedir** lo que de verdad necesita.

El resultado es **una asesoría entre tres participantes**:
- **el usuario,** que sabe qué quiere lograr;
- **el agente,** que pregunta, propone y enseña;
- **el software,** que es el único que sabe con exactitud qué se puede hacer, y lo confirma.

El agente y el software conversan en inglés con un protocolo común. El agente atiende al usuario en su propio idioma, con los términos exactos de la interfaz que el usuario ve en su pantalla. El documento define:
- el patrón;
- los roles y sus límites;
- lo que el software debe ofrecer;
- un contrato de idiomas;
- una frontera de confidencialidad;
- un protocolo de referencia (C5S-AP);
- una forma de medir si funciona.

---

## 1. El problema

Una skill que documenta todo tiene cuatro problemas:

1. **Gasta la atención del agente.** Cientos de funciones en memoria para usar cinco. Un contexto lleno de documentación que no se usa hace que el agente responda peor, y lo primero que falla es lo más delicado: la sintaxis exacta.
2. **Se desactualiza.** Cada versión nueva del software deja la skill un poco más vieja.
3. **Invita a inventar.** El agente «recuerda» una opción que suena bien y no existe.
4. **Solo mira un lado.** Explica la herramienta, pero no ayuda al usuario a decidir qué pedirle. El usuario que no conoce todo lo que el software puede hacer pide de menos, o pide algo impreciso.

## 2. La idea

> **La skill no enseña el software: enseña a preguntarle al software. Y le enseña al usuario a pedir.**

```
 Usuario   ◀──── su idioma ────▶   Agente de IA   ◀──── inglés (protocolo) ────▶   Software
 (cliente: sabe qué quiere,        (intérprete:                                   (especialista: sabe qué se
  decide)                           pregunta, propone, enseña)                     puede hacer, prueba, verifica)
```

Es la estructura de una **asesoría profesional**:
- el cliente explica qué necesita en su idioma;
- el intérprete lo escucha, le hace pocas preguntas y le propone opciones;
- el especialista confirma qué es posible y cómo.

Los dos profesionales hablan entre ellos en un idioma técnico común, y el cliente nunca necesita aprender ese idioma.

## 3. Los roles y sus límites

| Participante | Hace | Nunca… |
|---|---|---|
| **Usuario** | Dice qué quiere lograr; elige entre opciones; decide | necesita conocer el protocolo, la sintaxis ni el idioma técnico |
| **Agente** | Pregunta al software y al usuario; propone opciones; prueba; valida; explica y enseña | decide lo que le toca al usuario; usa algo que el software no confirmó; traduce a su manera un término de la interfaz |
| **Software** | Dice qué puede hacer y cómo, con ejemplos verificados; prueba sin consecuencias; valida; crea el resultado | le habla al usuario directamente; supone qué agente le pregunta; revela algo fuera de su alcance (sección 7) |

El agente (intérprete) puede ser una herramienta externa de IA (por línea de comandos o MCP) o un panel de asistente embebido dentro de la propia aplicación, llamando al mismo asesor.

## 4. Los cuatro trabajos de la skill

### 4.1 Preguntarle al software
La skill sabe **qué preguntar, en qué orden y cuándo parar**, no las respuestas:

1. **Mapa:** ¿qué temas cubres?
2. **Búsqueda por intención:** «quiero que el total del pedido cuadre con sus líneas» → ¿qué sirve?
3. **Ficha:** de lo elegido, sus opciones, sus reglas y un ejemplo que funciona.
4. **Posibilidad:** ¿puedes hacer esto? Un «no» con alternativa ahorra muchos intentos.
5. **Prueba:** córrelo sin guardar nada y dime qué sale.
6. **Validación:** revisa el trabajo completo antes de crearlo.

**Regla de oro: en el resultado no va nada que el software no haya confirmado.**

### 4.2 Preguntarle al usuario
Pocas preguntas y buenas, **siempre con opciones concretas** que salen de lo que el software dijo que puede hacer:
- **para quién es** (nivel, equipo, curso);
- **para qué es** (probar un sistema, enseñar, una demo, evaluar);
- **qué ya tiene** (un archivo anterior, un estilo propio).

**Regla de economía:** no preguntar lo que se puede deducir ni lo que tiene un buen valor por defecto. Si el pedido ya es claro, se trabaja sin preguntar.

### 4.3 Mostrar las posibilidades
El usuario descubre lo que la herramienta puede hacer **en el momento en que lo necesita, aplicado a lo suyo**:

> Puedo armarte los datos de la tienda de cualquiera de estas formas:
> 1. Limpios, para probar tu sistema.
> 2. Con errores a propósito (duplicados, llaves huérfanas), para practicar limpieza, con la clave de respuestas.
> 3. Las dos versiones, sucia y limpia, del mismo plano.

### 4.4 Enseñar a usar el software
La skill deja al usuario **más capaz que antes**:
- explica en una línea lo que hizo;
- dice **dónde está cada cosa en la interfaz**, con los nombres exactos que ve el usuario;
- enseña el atajo la segunda vez que pide lo mismo;
- gradúa la guía según la experiencia;
- **entrega un borrador para pulir en la interfaz:** el agente hace lo pesado y el usuario termina lo fino.

## 5. Lo que el software tiene que ofrecer: el asesor

Para que la skill pueda preguntar, el software necesita un **asesor**: un ejecutable de consola, un servidor MCP o los dos, con estas reglas:

1. **Única fuente de verdad:** responde desde el mismo código que usa la aplicación, con lo que trae la versión instalada.
2. **Respuestas cortas y estructuradas** en JSON, con límite de tamaño: una ficha cabe en una pantalla, y una búsqueda da de 3 a 5 resultados.
3. **Ejemplos verificados:** todo ejemplo que da se ejecuta en sus pruebas.
4. **El «no» con alternativa** y **errores con corrección**.
5. **Probar sin consecuencias.**
6. **Validación completa** antes de crear.
7. **Nunca interactiva:** no pregunta, no espera teclas, no abre ventanas. Si necesita una decisión del usuario, se la pide al agente.
8. **Estable y versionada.**
9. **El método también vive en el software:** una orden `guide` le enseña al agente cómo trabajar con esta aplicación y cómo conversar con el usuario. Así, un agente que nunca la vio aprende preguntándole.

Con esto, **la skill queda delgada y estable:** describe el método y no el catálogo. Cuando el software crece, la skill no cambia.

## 6. El contrato de idiomas

- **Inglés entre el agente y el software:** órdenes, claves y mensajes técnicos. Es donde los modelos son más precisos, y da un solo vocabulario para cualquier aplicación.
- **El idioma del usuario con el usuario:** explicaciones, opciones y preguntas.
- **Los términos oficiales los pone el software:** el agente declara el idioma del usuario y el software devuelve los nombres de la interfaz tal como aparecen en pantalla (`user_terms`). El agente los usa sin traducirlos a su manera, porque son los que el usuario va a buscar.
- **El contenido que se crea va en el idioma del usuario.** El protocolo nunca se filtra al contenido.
- **Transparencia a pedido:** si el usuario quiere ver qué se consultó, el agente se lo muestra, traducido.

Cada respuesta tiene **dos capas**: una estructurada para decidir (`ok`, `code`, datos) y una en lenguaje natural para entender (`message`, `suggestion`).

## 7. La frontera de confidencialidad

> **El asesor responde solo lo que el usuario podría hacer o ver en la interfaz, con el detalle necesario para hacerlo bien. Nada más.**

| Sí | Nunca |
|---|---|
| Opciones, valores por defecto, límites y reglas de uso | Código fuente, rutas, nombres internos |
| Ejemplos verificados y errores con corrección | Cómo está implementado por dentro |
| Dónde está cada cosa en la interfaz | Licencias, claves o mecanismos de protección |
| El formato del borrador que acepta | Documentos internos o datos del usuario que no se le dieron |

Se hace cumplir así:
- el contenido de las fichas se escribe a propósito para el agente;
- los errores internos se traducen a códigos públicos;
- una **prueba automática** recorre todas las respuestas posibles buscando lo que nunca debe aparecer.

## 8. Protocolo de referencia: C5S-AP

El patrón no depende de un protocolo en particular, pero necesita uno. **C5S-AP** es un protocolo abierto que **cualquier software, de cualquier autor, puede implementar**. Su primera adopción es la suite Coding5s (Ixim, K'awex, K'inClass y xlsFlow).

**El sobre de cada respuesta:**

```json
{"c5s_ap": "1.0",
 "app": {"name": "…", "version": "…"},
 "command": "explain",
 "ok": true,
 "data": {},
 "error": null,
 "ask_user": null,
 "user_terms": {"lang": "es", "terms": {}},
 "next": ["try", "validate"]}
```

**Órdenes generales:**

| Orden | Para qué |
|---|---|
| `hello --user-lang xx` | Saludo: aplicación, versiones, idioma del usuario y primer paso |
| `about` | Opcional: qué es C5S-AP, para cuando el usuario pregunta cómo funciona esto |
| `guide` | El método para trabajar con esta aplicación y con el usuario |
| `capabilities` | El mapa de lo que sabe hacer |
| `search "<intent>"` | De una intención a lo que sirve (3–5 resultados) |
| `explain <item…>` | La ficha, con un ejemplo verificado |
| `can "<task>"` | Sí o no, y la alternativa |
| `try <fragmento>` | Probar sin consecuencias |
| `validate <borrador>` | Revisar el trabajo completo |
| `build <borrador>` | Crear el resultado para pulirlo en la interfaz |

**Decisiones del usuario:** cuando el software necesita una, devuelve `ask_user`, con la pregunta en inglés para el agente y las opciones etiquetadas en el idioma del usuario. En MCP viaja como *elicitation*.

**Códigos de salida comunes:**

| Código | Significa |
|---|---|
| 0 | Bien |
| 1 | El borrador tiene errores que el agente corrige |
| 2 | Uso incorrecto |
| 3 | Versión |
| 4 | El software no aceptaría el resultado |
| 5 | Falta una decisión del usuario |
| 6 | La operación falló |
| 7 | No se sobrescribe sin permiso |
| 8 | Error interno |

**Transporte:** línea de comandos con JSON (obligatorio) y MCP (recomendado), sobre el mismo código. Cada agente solo agrega una envoltura delgada: una skill, un `AGENTS.md` o una línea de configuración MCP.

## 9. Un ejemplo completo

> **Usuario** (es): Necesito datos de una clínica para probar mi sistema de citas.
>
> **Agente → software:** `capabilities` · `search "appointments linked to patients and doctors"` · `can "payment date after its appointment"`
>
> **Software → agente:** tablas con llaves foráneas; desfase de fechas dentro de una tabla; *no* entre tablas, con la alternativa: «put the payment date in the appointment table».
>
> **Agente → usuario** (es): Te propongo pacientes, médicos, citas y pagos, con la fecha de pago siempre después de la cita. Dos preguntas:
> 1. ¿Los quieres **limpios** para probar, o también con **errores a propósito** (citas duplicadas, pagos sin cita)?
> 2. ¿Datos de **Guatemala** o de otro país?
>
> **Usuario:** Limpios, Guatemala.
>
> **Agente → software:** `try` de las relaciones · `validate` · `build` · `sample`
>
> **Agente → usuario:** Listo: `clinica.sql.iximx`. Ábrelo en Ixim Studio con doble clic. Si después quieres la versión con errores, enciende **«Errores a propósito»** en el panel derecho.

El usuario solo leyó español. Cada dato que recibió lo confirmó el software, y aprendió dónde está la opción que puede necesitar después.

## 10. Cómo se mide

Con un **banco fijo de pedidos reales**: claros, ambiguos y fuera de alcance, en varios idiomas y con más de un agente. Se califica cada pedido:

1. ¿El resultado abre válido en la interfaz?
2. ¿El resultado es coherente?
3. ¿Cuántas vueltas de validación necesitó?
4. ¿Inventó algo? Se comprueba solo: todo lo usado debe aparecer en una respuesta registrada del software.
5. ¿Explicó lo que está fuera de alcance, con una alternativa?
6. ¿Preguntó poco, con opciones, y solo lo necesario?
7. ¿Le dijo al usuario qué puede pulir en la interfaz?

La comparación natural es **A contra B**: el mismo banco con una skill de tipo manual y con una skill que pregunta.

## 11. Trabajos relacionados y qué aporta este patrón

Varias piezas ya existen y este patrón se apoya en ellas:
- **Líneas de comandos pensadas para agentes,** que se describen solas en tiempo de ejecución en lugar de cargar documentación en la memoria del agente. Por ejemplo, la propuesta de «hacer que la línea de comandos sea la documentación, consultable en tiempo de ejecución» (J. Poehnelt, *You Need to Rewrite Your CLI for AI Agents*) y herramientas como `egnyte/agentic-cli`, con salida solo en JSON y `--dry-run`.
- **Agentes que hacen preguntas** de opción múltiple al usuario antes de actuar.
- **La *elicitation* de MCP,** que permite a un servidor pedir datos al usuario durante una herramienta.

Lo que este documento agrega es **la combinación, con una intención y con reglas**:
1. **la skill como método, no como manual**, con la regla de no usar nada sin confirmar;
2. **la mitad del usuario:** ayudarle a pedir, mostrarle posibilidades reales en el momento justo y enseñarle la herramienta mientras trabaja;
3. **el método dentro del software** (`guide`), para que cualquier agente aprenda a usarlo preguntándole;
4. **el contrato de idiomas en tres capas:** inglés entre profesionales, el idioma del usuario con el usuario y los términos oficiales puestos por el software (`user_terms`);
5. **la frontera de confidencialidad** como parte del patrón, con su prueba;
6. **un protocolo abierto para cualquier software**, con un sobre, órdenes, códigos y niveles de conformidad estables;
7. **una forma de medirlo** con criterios fijos.

## 12. Adóptalo en tu propio software

Nada del patrón es exclusivo de un dominio. Un generador de datos, un cuaderno matemático, un editor de imágenes, un sistema contable, un CAD o un motor de horarios pueden convertirse en especialistas C5S-AP.

**Niveles de conformidad:**

| Nivel | Órdenes |
|---|---|
| **Básico** | `hello`, `guide`, `capabilities`, `explain` |
| **Completo** | lo básico + `search`, `can`, `try`, `validate`, `build` |
| **Completo + MCP** | lo completo + un modo servidor MCP sobre el mismo código |

**Pasos:**
1. Agrega a tu software un asesor sin ventanas (un ejecutable o un modo de consola).
2. Escribe el mapa (`capabilities`) y una ficha por cada elemento configurable (`explain`), cada una con un ejemplo que se ejecuta en tus pruebas.
3. Define un formato de borrador en texto, con `validate` y `build` sobre él.
4. Escribe `guide`: el método para el agente y las reglas de conversación con tus usuarios.
5. Pasa la prueba de contrato y la de confidencialidad.
6. Publica envolturas delgadas: una skill, un `AGENTS.md` y una línea de configuración MCP.

Los códigos de error usan tu propio prefijo de 2 a 4 letras. Tus órdenes propias usan el mismo sobre, y el prefijo `x-` si pudieran chocar con una orden general futura.

## 13. «¿Cómo funciona esto?»

Un usuario que ve trabajar a un agente con software C5S-AP puede preguntarle cómo lo hace. Una aplicación que decida implementar la orden opcional `about` permite al agente responder en su idioma, en pocas líneas: qué es C5S-AP, cómo trabajan juntos los tres participantes, que cualquier software puede implementarlo y el enlace a la especificación. El agente solo lo hace **cuando el usuario pregunta**: la asesoría nunca se convierte en publicidad, e implementar `about` es completamente opcional.

## 14. Estado

El patrón se está adoptando en la suite Coding5s:
- en **Ixim Studio** (datos sintéticos), con su asesor para crear planos;
- en **K'awex** (cuaderno matemático), con la suya para crear cuadernos de clase;
- después en **K'inClass** (horarios escolares) y **xlsFlow** (automatización de hojas de cálculo).

La especificación completa de C5S-AP y las plantillas de envoltura están en este repositorio: [spec/c5s-ap-1.0.es.md](spec/c5s-ap-1.0.es.md) y [templates/](templates/). La prueba de contrato reutilizable está en [contract-test/](contract-test/).

## Cómo citar

> Barrios, W. (2026). *Skills que preguntan: una asesoría entre el usuario, el agente de IA y el software* (v1.0). Coding5s. CC BY 4.0.

---

© 2026 Wilfredo Barrios / Coding5s. Licenciado bajo CC BY 4.0.
