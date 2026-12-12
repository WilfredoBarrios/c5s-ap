# C5S-AP · Consejo de asesores (borrador 0.1)

> *English version: [council-of-advisors.md](council-of-advisors.md)*

**Autor:** Wilfredo Barrios · Coding5s, Guatemala. **Licencia:** CC BY 4.0.

> **Estado:** borrador experimental, 11 de diciembre de 2026. **No forma parte de C5S-AP 1.0** y nada de lo que dice es obligatorio. Es una definición general, válida para cualquier software; cada aplicación que la pruebe define sus propios especialistas. Se publica para recibir comentarios (en los *issues* del repositorio) y dejar constancia de la idea.
>
> Supone conocida la especificación [C5S-AP 1.0](../spec/c5s-ap-1.0.es.md): sus nombres (usuario, intérprete, asesor, interfaz, ejecutor), su sobre, sus órdenes y sus códigos.

## 1. La idea

En la 1.0, cada software tiene **un solo asesor**, que es la única fuente de verdad. En el Consejo, ese conocimiento se reparte entre **varios asesores especialistas**, cada uno con un conjunto reducido de tareas, y un **asesor principal** que recibe al intérprete, lo dirige y aprueba el producto final.

```mermaid
sequenceDiagram
  participant U as Usuario
  participant I as Intérprete
  participant P as Principal
  participant X as Especialista X
  participant Y as Especialista Y
  I->>P: 1. ¿con quién hablo?
  P-->>I: con el especialista X
  I->>X: 2. preguntas específicas, directo
  X-->>I: su sección de la receta
  I->>P: 3. me falta algo que X no tiene
  P-->>I: con el especialista Y
  I->>Y: preguntas específicas, directo
  Y-->>I: su sección de la receta
  I->>P: 4. receta completa
  P->>X: evalúa tu sección
  P->>Y: evalúa tu sección
  Note over P,Y: valida todo, pone a trabajar juntos a X e Y, construye y aprueba
  P-->>I: producto + reporte
  I->>U: el reporte, traducido
```

**Mecanismo: el propio C5S-AP.** Cada especialista es un asesor normal de la 1.0 (mismo sobre, mismas órdenes, mismos códigos). El intérprete les habla igual que a cualquier asesor, y el principal les habla igual, como un cliente más. No se inventa ningún protocolo de comunicación. Si llamar al binario cada vez resultara lento, se usa JSON-RPC 2.0 por stdio con el proceso abierto (la base de MCP).

## 2. Quiénes participan

| Participante | Hace | Nunca |
|---|---|---|
| **Asesor principal** | Recibe al intérprete; tiene el **directorio** de especialistas; dirige al intérprete; define las claves del **Storehouse**; conoce la **estructura** de cada sección; al final valida, construye, aprueba y reporta | Retransmite las conversaciones con los especialistas; carga el conocimiento de los especialistas |
| **Especialista** | Responde lo de su área; enseña la forma de su sección; **evalúa el contenido** de su sección con sus propias reglas | Dirige al intérprete hacia otro especialista; escribe en el Storehouse; habla con otros especialistas |
| **Intérprete** | Pide dirección al principal; conversa con cada especialista; escribe la receta; lleva las decisiones del usuario al Storehouse; traduce el reporte | Une piezas por su cuenta sin la aprobación del principal |

**Un asesor es una unidad lógica, no un archivo.** Cada especialista puede ser su propio ejecutable, o un rol dentro de un ejecutable compartido con el principal. Para el intérprete es igual: la skill solo conoce al principal, y cuando el principal lo dirige hacia un especialista, su `next` dice **cómo llamarlo**:

```json
"next": {"advisor": "specialist_a", "invoke": ["<app>-a.exe"], "command": "explain", "topic": "..."}
```

o, si comparten ejecutable, `"invoke": ["<app>.exe", "--advisor", "specialist_a"]`. Cada especialista responde con el mismo sobre en los dos casos.

**Solo dirige el principal.** No hay líderes intermedios. Si un especialista recibe algo que no es de su área, responde «no es mío» y su `next` apunta al principal.

**Tamaño para una primera prueba:** pocos especialistas (hasta 5), para medir antes de crecer.

## 3. La receta del Consejo

Un solo archivo, que el intérprete va completando. **Cada sección tiene un dueño:** el especialista cuyas reglas la gobiernan. El intérprete la escribe guiado por ese especialista; el especialista no escribe archivos.

```yaml
council_recipe: "0.1"
goal: "<lo que el usuario quiere lograr>"
storehouse:
  user_lang:  {value: es,  from: user}
  <clave_a>:  {value: ..., from: user, asked_by: specialist_a}
  seed:       {value: 20261211, from: lead}
sections:
  specialist_a: {advisor: <app>-a, version: 0.1.0, ...}
  specialist_b: {advisor: <app>-b, version: 0.1.0, input_from: specialist_a.result, ...}
```

- Cada sección anota la **versión** de su especialista, para que la misma receta dé el mismo producto.
- Una sección puede **referenciar** a otra (`input_from: specialist_a.result`). El principal comprueba que la referencia exista y encaje.

## 4. El Storehouse (la Bodega)

Los recursos que comparten los especialistas, para que **nadie le pregunte al usuario lo mismo dos veces**. Como los asesores no tienen memoria, **el Storehouse viaja dentro de la receta.**

- **Claves:** las define el principal (`explain storehouse`), para que todos llamen igual a lo mismo. Siempre están el idioma del usuario y la semilla; las demás dependen de cada aplicación.
- **Cada entrada** anota de dónde salió (`user` o `lead`) y quién la pidió primero.
- **Cómo se usa:** el intérprete siempre envía la receta completa. El especialista **lee el Storehouse por sí mismo**: si la clave está, la usa; si falta, responde `ask_user` con esa clave y sus opciones reales. El intérprete pregunta una vez y escribe la respuesta en el Storehouse.
- **Quién escribe:** solo las decisiones del usuario (por medio del intérprete) y los valores comunes del principal. Los especialistas no escriben en él.

## 5. El directorio y la estructura

- Cada especialista declara en su `hello` una **ficha de directorio**: su área, palabras clave y la **forma de su sección** (qué campos lleva, de qué tipo, qué puede referenciar).
- El principal guarda solo eso. Con el directorio dirige (`search` del principal devuelve en `next` a qué especialista ir). Con las formas valida la **estructura** de cada sección. No sabe lo que sabe cada especialista, pero sí cómo debe verse lo que cada uno gobierna.

## 6. La validación, en tres niveles

| Nivel | Quién | Qué revisa | Cuándo |
|---|---|---|---|
| **Estructura** | Principal | Que cada sección tenga la forma declarada | Siempre que se le pide, y antes de construir |
| **Contenido** | Cada especialista | Que lo que está dentro de la estructura sea correcto según las reglas de su área, aunque la forma sea válida | Mientras el intérprete escribe su sección, y otra vez antes de construir, a pedido del principal |
| **Conjunto** | Principal, con los especialistas involucrados | Que las secciones encajen entre sí (lo que una sección usa de otra es lo que esa otra produce) | Antes de construir |

Una estructura correcta no garantiza un contenido correcto: por eso el contenido lo evalúa siempre su especialista.

## 7. Construir y aprobar

1. El intérprete entrega la receta completa al principal (`validate`, luego `build`).
2. El principal valida la estructura y el conjunto, y pide a cada especialista involucrado que evalúe su sección.
3. Si todo pasa, el principal pone a trabajar juntos a los especialistas, construye el producto en una carpeta temporal y **solo al aprobarlo** lo mueve a su lugar.
4. Entrega el producto y **un solo reporte** al intérprete, que lo traduce al usuario.

**Correcciones:** el principal y los especialistas corrigen **solo lo técnico** (un formato, una referencia rota, un valor con una corrección obvia). Lo que cambie lo que pidió el usuario vuelve como `ask_user`. **Toda corrección queda escrita en el reporte.**

**Si algo falla:** el error dice qué sección y qué especialista (`path: sections/<nombre>/…`), con su `suggestion`, y no queda ningún producto a medias. El intérprete vuelve con ese especialista a corregir. Versiones incompatibles: código de salida 3 de C5S-AP 1.0.

## 8. Garantías

1. **Un solo dueño por dato:** cada sección tiene un especialista dueño; el Storehouse solo lo escriben el usuario y el principal.
2. **Solo dirige el principal.**
3. **Los especialistas no hablan entre sí:** si uno necesita algo de otro, se resuelve con referencias entre secciones, que valida el principal.
4. **Sin ciclos** entre secciones.
5. **Validar antes de construir;** nada queda a medias.
6. **Una pregunta, una vez:** lo compartido vive en el Storehouse.
7. **Determinismo:** la misma receta, con las mismas versiones y la misma semilla, da el mismo producto.
8. **Confidencialidad:** cada asesor revela solo lo de su área (sección de confidencialidad de C5S-AP 1.0). El principal revela el directorio y las formas de las secciones, nunca el interior de los especialistas.

## 9. Conformidad (provisional)

Nivel **`full+council`**: el principal cumple el nivel Completo y cada especialista cumple al menos el Básico, con `validate` de su sección. La prueba de contrato comprueba las ocho garantías, que un especialista detiene un contenido incorrecto aunque la estructura esté bien, y que el reporte registra cada corrección.

## 10. Qué debe medir una prueba de concepto

| Medida | Pregunta |
|---|---|
| Memoria del intérprete | ¿Cuánto gasta al visitar a cada especialista? ¿Se pierde con 5? |
| Llamadas | ¿Cuántas idas y vueltas hace con el principal y con los especialistas? |
| Errores atrapados | ¿Los especialistas detienen errores que una sola validación de estructura dejaría pasar? |
| Preguntas al usuario | ¿El Storehouse evita de verdad las preguntas repetidas? |
| Tamaño y arranque | ¿Cuánto pesan y tardan los binarios, compartiendo carpeta y bibliotecas? |
| Mantenimiento | ¿Se puede actualizar un especialista sin tocar los demás? |

**Criterio de éxito:** el Consejo gana con claridad en al menos uno de estos puntos sin perder mucho en los demás, frente a la misma función hecha con un solo asesor.

## 11. Preguntas abiertas

- La forma exacta de la ficha de directorio y de la forma de cada sección.
- Si en el futuro se permiten especialistas de terceros.
- El nombre definitivo de la extensión (provisional: Consejo / *Council*).
