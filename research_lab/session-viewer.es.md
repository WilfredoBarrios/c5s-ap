# Visor de sesión: ver lo que pasa en una sesión C5S-AP

> *English version: [session-viewer.md](session-viewer.md)*

> **Laboratorio.** Esto ya funciona en dos aplicaciones de Coding5s (Ixim Studio y K'awex), pero **no forma parte de la especificación**. Aquí contamos qué hicimos, qué aprendimos y qué falta, para que se pueda discutir y, cuando esté probado en el campo, proponerlo como extensión opcional (`trace`).

## 1. La idea

Una sesión C5S-AP tiene tres partes: el usuario, el agente de IA (el intérprete) y el asesor de la aplicación. Normalmente solo se ve lo que el agente cuenta. El visor es una ventana aparte que muestra **todo lo que pasa en vivo**:
- los mensajes del usuario;
- cada orden que el agente le manda al asesor y cada respuesta;
- cada error y su corrección;
- en un Consejo, cada consulta del asesor principal a un especialista.

Funciona como el plástico transparente sobre un motor: no cambia nada, solo deja ver cómo funciona. Está pensado para quien desarrolla o evalúa una integración y no quiere confiar solo en lo que el agente dice que hizo.

**Lo que no es:**
- no es telemetría: nada sale de la computadora;
- no es obligatorio: es una herramienta opcional y no cambia ninguna respuesta del protocolo;
- no monitorea cualquier cosa: solo las sesiones que usan la aplicación y su skill. Si la sesión no la usa, deja de monitorear.

## 2. Cómo se arma

El asesor no ve la conversación del usuario con el agente. Por eso hay dos fuentes que escriben en el mismo registro:

1. **Los hooks del agente.** Los agentes de programación permiten correr un comando en ciertos momentos: al recibir un mensaje del usuario, antes y después de usar una herramienta y al terminar. Esos hooks anotan:
   - los mensajes del usuario y del agente;
   - las llamadas al asesor con su respuesta, incluidas las que fallan;
   - los tokens que se gastaron.
2. **El registro de la sesión:** un archivo JSON Lines por sesión, con una línea por evento. Cada línea dice quién habla con quién (`user → interpreter`, `interpreter → advisor`, `advisor → interpreter`, `lead → specialist`), la orden, el sobre de respuesta, el código de salida y el tiempo.

El **visor** es una ventana de la aplicación que lee ese archivo mientras se escribe.

Reglas que nos pusimos:
- Monitorear **nunca** cambia una respuesta ni un código de salida.
- Si el registro no se puede escribir, la sesión sigue igual. No aparece ni un aviso en `diagnostics`.
- El registro es local, y el usuario puede pedir que no se guarden sus mensajes.
- Un hook debe tardar muy poco. Algunos agentes esperan a que termine antes de seguir; en nuestras pruebas, un hook tarda menos de 100 ms.

## 3. Qué muestra la ventana

- **Una franja con los participantes:** el usuario, el agente (y su modelo, si el agente lo informa), el asesor y, en un Consejo, cada especialista con su versión.
- **Una línea de tiempo** con una fila por evento. Cada fila dice de quién y para quién es («Intérprete → Asesor», «Asesor → Intérprete», «Principal → Especialista»). Las correcciones se marcan, y se avisa cuando el agente usa un programa propio en lugar del asesor.
- **El detalle de cada fila:** al seleccionarla, se ve el JSON completo de la orden y de la respuesta, plegable y con un botón para copiarlo.
- **Contadores:** llamadas al asesor, errores, correcciones, tiempo y tokens.
- **Al terminar:** el visor deja de monitorear cuando el trabajo está listo, ofrece guardar la sesión y tiene un botón «Seguir monitoreando».

## 4. Lo que aprendimos con tres agentes

Lo probamos con Claude Code, Codex y Antigravity. Cada uno tiene su forma de configurar los hooks y sus propios detalles:

- **Identificar la sesión.** Cada agente expone el identificador de la sesión de otra manera (una variable de entorno, un archivo de entorno de la sesión o un campo en la entrada del hook). Sin eso, se mezclan sesiones o se pierden llamadas.
- **Hay que monitorear desde los hooks, no desde el asesor.** Algunos agentes corren los comandos en un sandbox donde el asesor no puede escribir fuera de su carpeta. Los hooks corren afuera y leen la respuesta del asesor desde la salida de la herramienta. Con eso llegamos a monitorear el 100 % de las llamadas, aun con el asesor sin poder escribir.
- **Los tokens se cuentan distinto en cada agente:**
  - en uno, la caché leída viene incluida en la entrada;
  - en otro, se suma la escritura en caché;
  - en un tercero, los tokens solo están en el archivo de transcripción.
- **Los formatos de configuración no perdonan.** En un agente, un evento mal anidado hace que se ignore todo el archivo de hooks. En otro, el usuario tiene que aprobar los hooks, y la aprobación se pierde si su definición cambia.
- **Las aplicaciones de escritorio empaquetadas** pueden tener su propia copia privada de la carpeta de datos del usuario. Si el estado del monitoreo se guarda ahí, la terminal y la aplicación no se ven entre sí. La solución fue guardarlo en una carpeta del perfil del usuario.

## 5. Lo que falta para proponerlo como extensión

1. Terminar las pruebas de campo con los tres agentes, incluidas las aplicaciones de escritorio.
2. Fijar el formato del registro (versión, campos obligatorios, límites de tamaño, privacidad).
3. Decidir qué parte es del protocolo (el formato del registro) y qué parte es de cada aplicación (la ventana, los hooks).
4. Un registro de ejemplo y una validación automática, como las del resto del repositorio.

## 6. Relación con otras ideas

El registro de una sesión monitoreada es la materia prima de una **sesión sintética** (ver [synthetic-sessions.es.md](synthetic-sessions.es.md)): una sesión completa, con cada respuesta del asesor verificable, que puede servir para evaluar agentes o para entrenar modelos.
