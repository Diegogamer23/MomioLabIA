# Revisión visual de MomioLab

## Referencias y captura

- Concepto seleccionado: tercera propuesta, imagen `C:\Users\santy\.codex\generated_images\01a1659a-9ede-7621-90d9-e4c65f1a49fb\exec-0b7d4fcf-d657-425c-94f4-c19aa8a6b1f0.png`.
- Implementación: `http://127.0.0.1:4180/`.
- Captura de implementación: capturas inline del navegador integrado mediante CUA; no se usó Playwright ni se movió el mouse. La vista estrecha del navegador integrado fue de aproximadamente 590 × 560 px. No se escribió un PNG al disco para respetar la instrucción del usuario.
- Estado observado: API conectada a football-data.org; panel de laboratorio en la vista inicial con Real Madrid vs Bayern München.

## Evidencia revisada

- Vista inicial: marca MomioLab, navegación, estado de la fuente, encabezado, ilustración de cancha, historial de 7,994 partidos, resumen de 12 variables y comparación de modelos.
- Vista de variables en pantalla angosta: cada fila pasa a una ficha con etiquetas visibles para variable, definición, regla de cálculo, unidad y valor; la lectura no depende de un desplazamiento horizontal.
- Vista de variables amplia: mantiene una cuadrícula tipo hoja de cálculo con encabezados fijos, filas alternadas y valores alineados; conserva el buscador y el cierre.
- Recorrido de exposición: ocho diapositivas integradas con flechas, indicadores, contador, barra de avance y controles de teclado. Se recorrieron las ocho con teclado y se comprobó que Anterior regresa a la diapositiva previa.
- La comparación muestra Naive Bayes y Random Forest, sus probabilidades, momio matemático y señales de cada modelo.
- El calendario conectado carga 15 partidos de Champions; 13 tienen nombres que coinciden con el historial y pueden analizarse. Los otros 2 muestran la explicación de cobertura.
- Los flujos interactivos revisados incluyen intercambio de equipos, análisis, cambio de algoritmo, señales, variables, filtros del calendario, cobertura y estado de fuente.

## Hallazgos

- No se observan defectos visuales P0, P1 o P2 en las vistas revisadas.
- La jerarquía, el contraste, los acentos violeta y lima, las tarjetas y la ilustración respetan el concepto seleccionado.
- Las definiciones, cálculos, unidades y valores visibles se separan; la tabla responsive evita esconder anotaciones en el ancho del navegador integrado.
- La presentación incluye explicación de datos, 12 variables, Naive Bayes, Random Forest, validación temporal, probabilidades y límites del prototipo.
- El salto de línea del título es intencional y queda controlado por el HTML.
- Limitación de cobertura: la API entrega 15 partidos; solo 13 cruces son directamente predecibles con equipos del CSV local. La interfaz indica los casos no cubiertos.
- Las pruebas técnicas de sintaxis, compilación, API y `git diff --check` terminaron correctamente.

## Historial

- El usuario eligió la tercera dirección visual, pidió mostrar las 12 variables históricas y que funcionaran los botones.
- A petición del usuario, se evitó Playwright y no se usó el mouse; la revisión se hizo con el navegador integrado y llamadas de captura/lectura CUA.

## Resultado final

final result: passed
