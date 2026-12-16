# «Conectar con tu IA»: instalar la skill desde la aplicación

> *English version: [skill-installer.md](skill-installer.md)*

> **Laboratorio.** Esto ya funciona en dos aplicaciones de Coding5s (Ixim Studio y K'awex), pero **no forma parte de la especificación**. Aquí contamos cómo lo hicimos y qué aprendimos, como referencia para quien implemente C5S-AP.

## 1. El problema

Para que un agente de IA use una aplicación con C5S-AP, necesita la skill de esa aplicación en la carpeta donde ese agente busca sus skills. Hacerlo a mano implica varios comandos y conocer la carpeta y el formato de cada agente, que además cambian seguido. Casi nadie lo va a hacer bien a la primera.

## 2. La idea

Un menú **Herramientas → «Conectar con tu IA…»** dentro de la aplicación. Abre una ventana con una fila por agente:
- Claude Code;
- Codex;
- Antigravity;
- **Personalizado**, para cualquier otro agente: eliges la carpeta o copias las instrucciones.

La aplicación detecta qué agentes están instalados **sin ejecutarlos** y marca cada fila como detectada, no detectada o con una skill de una versión anterior. Con un botón se instala, se actualiza o se quita la skill de cada uno.

## 3. Las reglas que nos pusimos

1. **Ver antes de instalar.** «Ver la skill…» muestra exactamente qué archivos se van a escribir y en qué ruta. Si es una actualización, muestra también la diferencia con la versión instalada.
2. **Pedir confirmación** antes de escribir en una carpeta global del agente.
3. **No sobrescribir lo que el usuario cambió.** Antes de escribir, se guarda una copia de respaldo y la huella (hash) de lo que se instaló:
   - si el archivo instalado ya no coincide con ninguna versión publicada, es porque el usuario lo cambió a mano. En ese caso no se toca, y se ofrece «Reemplazar…» con una explicación.
   - Es el mismo espíritu del código de salida 7 de C5S-AP: no sobrescribir.
4. **La skill la genera el asesor.** Una orden de solo lectura del asesor devuelve el texto de la skill para cada agente, y la aplicación lo escribe en su lugar. Así la skill nunca queda más vieja que el asesor instalado, y el asesor sigue sin escribir fuera de su carpeta de salida.
5. **Cada agente con su formato.** Las carpetas y los encabezados de la skill cambian según el agente; cada uno tiene su adaptador.
6. **Una sola lógica, dos puertas.** El mismo módulo sirve para la ventana y para una orden de consola, y se prueba con carpetas falsas, nunca con la configuración real del usuario.
7. **Separado del monitoreo.** Los hooks del visor de sesión se instalan desde otra ventana, «Modo desarrollador…», con las mismas reglas. Instalar la skill no activa el monitoreo.

## 4. Lo que aprendimos

- Las rutas y formatos de cada agente hay que verificarlos en su documentación **actual** antes de cada versión: cambian entre versiones.
- El usuario no sabe qué es una carpeta de skills, y no tiene por qué saberlo. La ventana tiene que hablar de «conectar» y de «tu IA», no de rutas. Las rutas se muestran solo en «Ver la skill…».
- Una skill corta funciona mejor. El conocimiento vive en el asesor, y la skill solo enseña el método (una página, como dice C5S-AP).
- Con el historial de huellas de las skills publicadas, la aplicación distingue entre «versión anterior» (se puede actualizar sola) y «cambiada a mano» (se pregunta antes de tocarla).

## 5. Preguntas abiertas

1. ¿Debería C5S-AP recomendar una orden estándar del asesor para generar la skill de cada agente, para que cualquier aplicación pueda ofrecer este instalador?
2. ¿Conviene un formato común para el historial de huellas de las skills publicadas?
3. ¿Cómo se maneja una instalación por proyecto (dentro de un repositorio) frente a una global?
