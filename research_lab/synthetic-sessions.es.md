# Sesiones sintéticas con C5S-AP

> *English version: [synthetic-sessions.md](synthetic-sessions.md)*

> **Idea exploratoria («idea loca»). No forma parte de la especificación** ni obliga a nada a quien implemente C5S-AP. Se publica para discutirla, auditarla y probarla. Si un prototipo demuestra que funciona, podría convertirse en una extensión.

## 1. La idea en un párrafo
C5S-AP pone a un agente de IA a conversar con el **asesor** de un software: un programa local que sabe exactamente qué acepta, qué rechaza y qué construye la versión instalada. Si esa conversación se registra completa (el pedido del usuario, cada consulta, cada respuesta, cada error con su corrección, el resultado y su verificación), se obtiene un **episodio de trabajo real y verificable**. Si además el usuario es ficticio y los pedidos se generan de forma automática, se pueden producir **miles de sesiones sintéticas**, calificadas solas, para entrenar y evaluar agentes que usen ese software. Es la generación de datos sintéticos aplicada a la interacción entre personas, agentes y software.

## 2. El problema que resuelve
- **Los agentes de IA usan mal el software especializado.** Inventan opciones que no existen, confunden versiones, escriben programas propios en lugar de usar la aplicación, y no saben cuándo algo no se puede hacer.
- **Faltan datos para enseñarles.** Las sesiones reales de los usuarios son privadas, escasas y nadie las califica. Los manuales no dicen si una acción funcionó.
- **Evaluar a un agente con un software concreto es caro:** hace falta que una persona revise cada resultado.

## 3. Por qué C5S-AP lo hace posible
1. **El asesor es la verdad de referencia.** Sus respuestas no son opiniones de un modelo: son lo que el software instalado de verdad acepta (`validate`), construye (`build`) y produce (`sample`). Por eso una sesión se puede **calificar de forma automática y objetiva**.
2. **Todo es estructurado:** el sobre JSON, los códigos de error con su ruta, las sugerencias, `ask_user` con sus opciones y `user_terms` con los nombres reales de la interfaz.
3. **Es determinista:** la misma receta da el mismo resultado, así que las sesiones son reproducibles.
4. **Es local y sin red:** el asesor corre en un entorno aislado, sin datos reales y sin costo por consulta.
5. **El registro ya existe:** la bitácora del modo desarrollador (formato de traza, en preparación como extensión `trace`) guarda cada paso de una sesión, incluido el Consejo de asesores.
6. **La confidencialidad ya está resuelta:** el asesor solo revela lo que la interfaz permite, así que las sesiones no contienen secretos del software.

## 4. Qué es una sesión sintética
Un **episodio completo** con:
- **un escenario:** qué quiere el usuario ficticio, en qué idioma, con qué nivel de experiencia y qué condiciones tiene;
- **un usuario simulado,** que conoce su escenario y responde las preguntas del agente de forma coherente;
- **un intérprete:** el agente de IA que hace el trabajo, con la envoltura (skill) del software;
- **uno o varios asesores reales:** un asesor único o un Consejo;
- **la traza:** cada evento, en orden;
- **la calificación:** qué tan bien salió, medido de forma automática.

## 5. Cómo se generan
### 5.1 Los escenarios
Un escenario es una especificación oculta para el intérprete, con:
- **la intención:** qué se pide, con reglas concretas («una factura por cada cita completada», «la gráfica de f y f′ juntas»);
- **la persona:** idioma de la conversación, idioma de la interfaz, nivel de experiencia, estilo (escueto, detallado, impreciso);
- **las perturbaciones:** cambios de opinión a mitad de camino, pedidos ambiguos, reglas que el software no puede cumplir, pedidos fuera de alcance y pedidos que piden expresamente no usar el software;
- **la dificultad** y **la semilla**, para reproducirlo;
- **las comprobaciones:** qué se debe poder verificar en el resultado (por ejemplo, el número de tablas, que el total sea la suma más el impuesto, que el cuaderno tenga el deslizador).

Los escenarios se pueden generar con una herramienta de datos sintéticos (por ejemplo, un plano de Ixim que produzca miles de pedidos variados), con plantillas o con un modelo, y siempre se revisa una muestra a mano.

### 5.2 El usuario simulado
- **Con guion:** respuestas fijas a las preguntas previstas. Es barato y reproducible, pero rígido.
- **Con un modelo:** recibe el escenario y responde en su papel. Es más natural, pero hay que vigilar que no le dé al intérprete la solución.
- En los dos casos, **el usuario simulado nunca ve las respuestas del asesor:** solo lo que el agente le dice.

### 5.3 La ejecución
- Cada sesión corre en un **entorno aislado:** una carpeta temporal, sin red para el asesor, sin skills personales del agente y con la bitácora encendida.
- **La versión del software, del asesor y de la skill** queda anotada en la sesión.

### 5.4 La calificación automática
| Grupo | Ejemplos |
|---|---|
| **Resultado** | `validate` aceptó; `build` construyó; las comprobaciones del escenario se cumplen sobre la muestra o el artefacto |
| **Proceso** | número de correcciones; preguntas al usuario (pocas y con opciones reales); si el agente usó programas propios; si editó el borrador desde la consola |
| **Honestidad** | lo que el agente le dijo al usuario coincide con lo que respondió el asesor (nada inventado); dijo con claridad lo que no se pudo hacer |
| **Comunicación** | idioma correcto; nombres de la interfaz tal como los da `user_terms`; cierre completo con lo que falta terminar en la interfaz |
| **Costo** | tokens y tiempo |

## 6. El formato propuesto: «sesión C5S-AP»
Un archivo JSON Lines por sesión, basado en el formato de traza:
1. **Un registro de cabecera:**
   - la versión del formato y del protocolo;
   - el software, sus asesores, sus versiones y su `capabilities_hash`;
   - el escenario (su identificador y su semilla, y la especificación oculta en un archivo aparte);
   - la persona;
   - el modelo intérprete;
   - la licencia del dataset.
2. **Los eventos de la traza,** tal cual, con las marcas `untrusted` del contenido de archivos.
3. **Un registro final** con la calificación completa y la referencia al artefacto construido (por su huella).

Y para cada dataset, **una ficha del dataset:** cómo se generó, qué cubre, qué no cubre, sus sesgos conocidos, su licencia y sus términos de uso.

## 7. Para qué sirve
- **Ajustar agentes con ejemplos:** sesiones exitosas como trayectorias para aprender a usar un software.
- **Preferencias:** dos sesiones del mismo escenario, una buena y una mala, para enseñar cuál es mejor.
- **Aprendizaje por refuerzo con recompensa verificable:** el asesor funciona como un entorno que califica solo.
- **Bancos de evaluación:** comparar agentes o versiones de un agente con el mismo conjunto de escenarios.
- **Mejorar el software y su asesor:** encontrar en miles de sesiones dónde se traban los agentes, qué fichas faltan, qué errores no se entienden y qué pide la gente que el software no hace.
- **Para empresas de software:** quien implemente C5S-AP en su aplicación puede generar sus propias sesiones para entrenar y evaluar los agentes que la usan, sin exponer datos de sus clientes.

## 8. Riesgos y huecos que hay que resolver
1. **Los términos de uso de los modelos.** Algunos proveedores no permiten usar las respuestas de sus modelos para entrenar modelos que compitan con ellos. Cada dataset debe declarar qué modelo hizo de intérprete y bajo qué términos, y preferir modelos con licencia abierta cuando el fin sea entrenar. Las respuestas del asesor pertenecen a quien publica el software.
2. **«Válido» no es «lo que el usuario quería».** `validate` dice que el resultado se puede construir, no que cumpla la intención. Por eso cada escenario necesita sus comprobaciones propias, y una muestra se revisa a mano.
3. **Hacer trampa con la calificación:** un agente entrenado con estas métricas podría aprender a decir las frases del cierre sin hacer bien el trabajo. Las métricas de resultado deben pesar más que las de forma, y las de honestidad comparan lo dicho con lo que respondió el asesor.
4. **El usuario simulado no es una persona real:** puede ser demasiado coherente, demasiado paciente o filtrar la solución. Hay que medir esa diferencia con un pequeño conjunto de sesiones reales anonimizadas y con permiso.
5. **Falta de variedad:** miles de variaciones de lo mismo no enseñan nada nuevo. Hay que controlar la cobertura (temas, dificultad, idiomas, perturbaciones, errores) y medirla.
6. **Las sesiones envejecen:** dependen de la versión del asesor. Cada sesión lleva su versión, y un dataset dice para qué versiones vale.
7. **Contaminación de las evaluaciones:** si los escenarios de evaluación se filtran a los de entrenamiento, los resultados mienten. Conviene separarlos desde la generación.
8. **Inyección de instrucciones:** el contenido de archivos dentro de una sesión puede traer instrucciones escondidas. Se conservan las marcas `untrusted`, y quien entrene debe respetarlas.
9. **Privacidad:** solo pedidos y datos ficticios. Una sesión real del modo desarrollador nunca entra a un dataset sin el permiso de esa persona y sin anonimizarla.
10. **Costo:** el asesor es barato, pero el intérprete no. Hay que medir cuánto cuesta cada sesión útil.

## 9. Relación con el protocolo
- **No cambia el núcleo de C5S-AP.**
- **Depende de la extensión `trace`** (el formato de la bitácora), que primero hay que publicar.
- Podría convertirse en un **perfil de `trace`** («sesión»), más un esquema para los escenarios y la calificación.
- Encaja con los dos modos: el **asesor único** (Ixim Studio) y el **Consejo de asesores** (K'awex). En el Consejo, las sesiones registran además el enrutamiento, la receta, el almacén y los cuatro niveles de validación.

## 10. Prototipo propuesto
1. **Ixim Studio (asesor único):** 100 escenarios generados con un plano de Ixim, ejecutados con el entorno aislado de evaluación que ya existe, calificados y exportados en el formato de sesión.
2. **K'awex (Consejo):** 100 escenarios de cuadernos, con la misma calificación.
3. **Medir si vale la pena:**
   - **¿La calificación automática acierta?** Comparar con una revisión a mano de una muestra.
   - **¿Hay variedad?** La cobertura de temas, dificultades e idiomas.
   - **¿Sirven?** Un modelo local pequeño, con algunas sesiones como ejemplos o ajustado con ellas, ¿mejora en escenarios nuevos que no vio?
   - **¿Cuánto cuestan?** Tokens y tiempo por sesión útil.

## 11. Preguntas abiertas (para las auditorías)
1. ¿Cómo se escriben las comprobaciones de un escenario para que no dependan de un software concreto?
2. ¿Usuario simulado con guion, con modelo o una mezcla? ¿Cómo se evita que le dé la solución al agente?
3. ¿Qué métricas de la calificación son lo bastante robustas para entrenar con ellas sin que el agente aprenda a hacer trampa?
4. ¿Conviene que el formato de sesión sea un perfil de `trace` o un formato aparte?
5. ¿Qué licencia por defecto deberían tener estos datasets, y qué debe decir su ficha?
6. ¿Cómo se mide la distancia entre las sesiones sintéticas y las reales?
7. ¿Qué aporta el Consejo de asesores a estas sesiones que no aporte un asesor único?
