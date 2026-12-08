# Arranque · Examen práctico SCC-1010

- Nombre completo: Rider Jesus Tzuc Canto
- Matrícula: 9602
- Tarjeta: 3
- Fecha y hora real de inicio: 11:30 am del 07/12/2026
- Sistema operativo y versión: Windows 11
- Versión de Python: > 3.11
- Versión de Matplotlib: 3.10.8

## Recorte elegido
- Región: Bécal, Campeche.
- Periodo: enero de 2023 a diciembre de 2025.
- Variable principal: cantidad mensual de piezas vendidas, desglosada en seis categorías artesanales.
- Archivo de análisis: `datos/dataset_becal_categorias_simulado.csv`.
- Naturaleza: SIMULACIÓN derivada de totales municipales que el CSV base ya identifica como HIPOTÉTICOS.
- Motivo: explorar cómo se distribuye un escenario de ventas entre categorías y cómo varía por mes, sin presentarlo como registro comercial real.

## Pregunta que guía las figuras
¿Cómo varía la cantidad mensual SIMULADA de piezas vendidas entre seis categorías artesanales de Bécal durante 2023–2025 y qué patrones temporales y diferencias entre categorías aparecen en el escenario?

## Origen y limitaciones de los datos
`datos/dataset_becal.csv` es el archivo base recibido para el proyecto. Su campo `origen` identifica las cifras municipales como HIPOTÉTICAS y las columnas nacionales como REAL INEGI. La documentación suministrada no incluye aquí el enlace, tabla ni ficha técnica completa de INEGI; esa referencia debe verificarse y completarse antes de atribuir una serie nacional a una publicación específica.

El generador `src/generar_dataset.py` selecciona los 36 registros mensuales de Bécal y distribuye por categoría la producción y las ventas hipotéticas mediante participaciones y factores definidos explícitamente en el código. La semilla fija hace reproducible el resultado. Los valores por categoría, los precios unitarios e ingresos son SIMULADOS. No permiten afirmar qué producto se vende más en la realidad.

Categorías de simulación: sombreros de jipi; abanicos; bolsas y carteras; joyería y accesorios; canastos y artículos del hogar; figuras decorativas. Las participaciones, patrones estacionales y factores de precio son supuestos didácticos, no porcentajes observados.

## Restricciones de la tarjeta 3
- A: ancho 85 mm; la tarjeta indica `jet`. Se usará `viridis` para la variable cuantitativa secuencial porque `jet` introduce bandas perceptuales y no cumple adecuadamente la verificación 6 (paleta apropiada y legible en escala de grises). La sustitución debe explicarse en el reporte.
- B: elevación 15°, azimut 135°; luz azimut 135°, altura 30°.
- B3: rotación −30° alrededor del máximo P; después traslación (+10, −5) en unidades de las coordenadas de la rejilla.
- C: 6 clases; Sankey.
- D: N = 6 pasos de A a B (6 intervalos y 5 cuadros intermedios; 7 cuadros incluyendo los extremos), 15 fps, giro 90°, easing de entrada aplicado a la cámara, duración máxima 8 s.

## Nota sobre la pregunta y la originalidad
Antes de cerrar esta elección, comprobar que la combinación exacta de variable/categorías/región/periodo no se haya utilizado en tareas anteriores ni aparezca en el artículo del equipo. Si coincide, modificar el recorte y actualizar pregunta, scripts y reporte.
