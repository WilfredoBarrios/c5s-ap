# Guía del Consejo de asesores

> *English version: [council.md](council.md)*

El [Consejo de asesores](../extensions/council-of-advisors.es.md) es una extensión opcional (borrador 0.2.1), no parte de C5S-AP 1.0: un asesor líder coordina a varios asesores especialistas. Esta guía no es normativa y solo señala sus secciones; si no coinciden, manda la extensión.

## Cuándo no usarlo

- **Un equipo y un formato de proyecto: usa la [guía del Asesor único](single-advisor.es.md).** Eso cubre a la mayoría del software.
- **El Consejo es para suites** con varios equipos, o módulos independientes con reglas propias, conectados por puertos: lo que uno produce, otro lo toma como entrada. Divide por contratos, no por cantidad ([sección 17](../extensions/council-of-advisors.es.md#17-adopción-de-un-asesor-a-un-consejo)).
- **¿No estás seguro?** Empieza con un asesor. La [sección 16](../extensions/council-of-advisors.es.md#16-pruebas) dice cómo comparar los dos con el mismo banco de pedidos; quédate con el Consejo solo si gana con claridad.

## Lo que sigue valiendo

Todo lo de la [guía del Asesor único](single-advisor.es.md) vale para cada asesor: el análisis, la confidencialidad, las fichas verificadas al compilar, los errores con sugerencia, `user_terms`, el rendimiento, el empaquetado y la prueba de contrato. En los dos modos cada asesor es Básico o Completo: el líder es Completo y declara `full+council`; cada especialista declara Básico y añade `validate`, `try` y `build` de sus propias secciones ([sección 3](../extensions/council-of-advisors.es.md#3-conformidad)).

## Pasos

1. **El líder y los especialistas** ([sección 2](../extensions/council-of-advisors.es.md#2-roles-fuentes-de-verdad-y-fronteras-de-confianza)). Dale a cada especialista un área con reglas propias y una forma de sección propia. Empieza con un solo ejecutable y `--advisor <id>`. Por qué: mides el Consejo antes de pagar el costo de varios procesos.
2. **El registro local** ([sección 4](../extensions/council-of-advisors.es.md#4-identidad-de-los-asesores-y-registro-local)), que escribe tu instalador junto al líder. Por qué: es la única lista de lo que el agente puede ejecutar, y ningún asesor puede agregarle nada.
3. **Las tarjetas del directorio** ([sección 5](../extensions/council-of-advisors.es.md#5-el-directorio)). En 0.2.1 una tarjeta declara `sections` por nombre, cada una con la versión y la huella de su esquema, `inputs` y `outputs`; el esquema completo sale de `explain --schema <sección>`. Por qué: el `hello` del líder se mantiene pequeño con muchos especialistas.
4. **El enrutamiento** ([sección 6](../extensions/council-of-advisors.es.md#6-enrutamiento-dataroute)): el `search` del líder devuelve `data.route`, y `next` conserva su sentido de 1.0.
5. **La receta con secciones y puertos** ([sección 7](../extensions/council-of-advisors.es.md#7-la-receta-del-consejo)). Cada especialista recibe solo su proyección ([sección 7.4](../extensions/council-of-advisors.es.md#74-proyección)).
6. **El Almacén** ([sección 8](../extensions/council-of-advisors.es.md#8-el-almacén)) existe solo en el Consejo; con un asesor único, los valores compartidos viven en el borrador. El líder llena primero los buenos valores por defecto y pregunta el resto en una sola tanda.
7. **Los sellos** ([sección 9.3](../extensions/council-of-advisors.es.md#93-el-sello-de-validación)). Comprueba los tuyos contra los ejemplos publicados con [check_examples.py](../extensions/council/README.md). Por qué: un sello calculado de otra forma marca como `stale` secciones que están bien.
8. **Los cuatro niveles de validación** ([sección 10](../extensions/council-of-advisors.es.md#10-validación-en-cuatro-niveles)), para que lo que acepta el `validate` del líder lo construya su `build`.
9. **La construcción y la publicación** ([sección 11](../extensions/council-of-advisors.es.md#11-construcción-verificación-y-publicación)), con `status` para decirle al agente en qué punto está el trabajo ([sección 11.5](../extensions/council-of-advisors.es.md#115-status)).
10. **La skill apunta solo al líder.** Los especialistas se encuentran por el `hello` del líder y se ejecutan por el registro ([sección 4](../extensions/council-of-advisors.es.md#4-identidad-de-los-asesores-y-registro-local)). Por qué: una skill que lista especialistas se queda vieja y abre un segundo camino para ejecutar cosas.
11. **Comprueba:** la prueba de contrato de 1.0 en cada asesor y las pruebas de aceptación de la [sección 16](../extensions/council-of-advisors.es.md#16-pruebas).
