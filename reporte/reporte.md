# Examen práctico SCC-1010· Rider Jesús Tzuc Canto · 9602

Tarjeta: 3 · Inicio: [HH:MM] · Commit final: [hash]

**Recorte:** Bécal, Campeche; ventas mensuales de seis categorías artesanales; periodo enero de 2023 a diciembre de 2025 (`6 categorías × 36 meses = 216 celdas`). Los totales municipales del archivo base (`datos/dataset_becal.csv`) son HIPOTÉTICOS y el reparto por categoría es SIMULADO (`src/generar_dataset.py`, semilla `20261207`).

**Pregunta:** ¿Cómo varía la cantidad mensual SIMULADA de piezas vendidas entre seis categorías artesanales de Bécal durante 2023–2025 y qué patrones temporales y diferencias entre categorías aparecen en el escenario?

> **Advertencia:** todos los valores por categoría son simulados (`datos/dataset_becal_categorias_simulado.csv`, semilla `20261207`) y se distribuyen desde totales municipales que el CSV base (`datos/dataset_becal.csv`) identifica como HIPOTÉTICOS. No describen ventas observadas ni permiten afirmar qué artesanía se vende más en la realidad.

## Restricción de la tarjeta que contradice la lista

La tarjeta 3 indica la paleta `jet` («para distinguir mejor los valores»). Esta restricción contradice la **verificación 6** (*paleta según el tipo de variable y legible en escala de grises*): `jet` tiene saltos abruptos de luminancia que introducen fronteras falsas en una variable cuantitativa continua y dificultan conservar un orden perceptual al imprimirse en escala de grises. En su lugar apliqué la paleta secuencial `viridis` con normalización logarítmica (`evidencia/auditoria_grises/A_decidida_gris.png`); no usé una paleta divergente (`RdBu_r`) porque las ventas mensuales son magnitudes estrictamente positivas sin un cero neutro de referencia.

## A. Figura por defecto contra figura decidida

![Figura A1. Comparación lado a lado (salidas/A_antes_despues.png) entre la figura por defecto de Matplotlib y la figura decidida a 85 mm de ancho y 300 dpi.](../salidas/A_antes_despues.png)

| # | Verificación | Por defecto | Decidida | Qué mirar en la figura |
| --- | --- | --- | --- | --- |
| 1 | Ancho final y resolución | Falla: 6.40 × 4.80 in (162.6 mm) a 100 dpi | Cumple: 85.0 mm (3.3465 in) × 122.0 mm a 300 dpi + PDF | Medir `salidas/A_decidida.png` (1003 × 1440 px a 300 dpi = 84.92 mm) y `salidas/A_decidida.pdf` (85.0 mm). |
| 2 | Texto mínimo 8 pt al tamaño final | Falla: 10 pt en 6.40 in encoge a 5.23 pt al escalar a 85 mm | Cumple: 8.00 pt reales al imprimir a 85 mm | Revisar marcas de eje, barra de color, columna de medias y pie en `A_decidida.png` (todo ≥ 8.00 pt). |
| 3 | Ejes con variable y unidades | Falla: índices crudos `0–36` y `0–6` sin nombre ni unidades | Cumple: «Categoría artesanal» y «Mes (marcas cada 3 meses; línea blanca = enero)» | Revisar eje X (`2023`, `2024`, `2025` con marcas trimestrales) y eje Y con las 6 categorías en `A_decidida.png`. |
| 4 | Barra de color con etiqueta y unidades | Falla: no incluye barra de color | Cumple: barra horizontal en escala log etiquetada en `piezas/mes` | Revisar debajo del eje X: «Piezas vendidas (piezas/mes, escala log)» y marcas `1,000`, `2,000`, `5,000`, `10,000`. |
| 5 | Leyenda clara si hay más de una serie | Falla: las seis filas no tienen nombre | Cumple: nombre de categoría en cada fila y media a la derecha | Las seis categorías se leen directamente en el eje Y sin superponer trazos ni requerir leyenda aparte. |
| 6 | Paleta según variable y legible en grises | Parcial: `viridis` lineal aplasta 5 de las 6 filas en el mismo morado | Cumple: `viridis` con escala logarítmica (`LogNorm`) auditada en grises | Revisar `evidencia/auditoria_grises/A_decidida_gris.png`: las 6 filas distinguen sus ciclos estacionales. |
| 7 | El color no es la única pista | Falla: sin nombres, fechas ni valores numéricos | Cumple: etiquetas textuales en Y, años en X y media numérica a la derecha | Comprobar la columna derecha «Media 2023–25 (piezas/mes)»: `7,931`, `2,035`, `1,821`, `1,212`, `1,223`, `1,058`. |
| 8 | Tipo de gráfica responde a pregunta y dato | Falla: solo resalta la fila inferior amarilla; las otras 5 parecen planas | Cumple: mapa de calor 6 categorías × 36 meses con escala log | Permite comparar simultáneamente magnitud entre categorías y oscilación mensual 2023–2025. |
| 9 | Barras desde cero; incertidumbre visible/declarada | Falla: sin barras y sin nota de incertidumbre | Cumple: sin barras y con incertidumbre declarada en el pie | Revisar pie inferior de `A_decidida.png`: «no son ventas observadas ni tienen incertidumbre estimada». |
| 10 | Datos simulados declarados | Falla: no indica que los datos son simulados | Cumple: título y pie declaran escenario simulado | Revisar título «Ventas mensuales SIMULADAS · Bécal» y pie «DATOS SIMULADOS... HIPOTÉTICOS». |
| 11 | Pie autosuficiente con fuente | Falla: carece de pie de figura | Cumple: pie autosuficiente con CSV, semilla y script | Revisar pie de `A_decidida.png`: cita `datos/dataset_becal.csv`, semilla `20261207` y `src/parte_a.py`. |
| 12 | Script reproduce desde dato crudo | Parcial: llamada mínima aislada | Cumple: `python reproducir.py` regenera desde el CSV | Ejecutar `python reproducir.py` y verificar regeneración limpia de `A_decidida.png` y `.pdf`. |

**Cambios:**

- **Paleta `viridis` y barra horizontal (Tema 2, verificaciones 4 y 6):** Decidí sustituir `jet` por `viridis` y colocar una barra de color horizontal debajo del gráfico; descarté mantener `jet` porque presenta problemas de uniformidad perceptual y legibilidad en grises. También descarté una barra vertical lateral porque restaba espacio horizontal dentro de los `85 mm`.
- **Escala de color logarítmica `LogNorm` (Tema 2, verificaciones 6 y 8):** Decidí aplicar escala logarítmica con marcas en `1,000`, `2,000`, `5,000` y `10,000 piezas/mes`; descarté la escala lineal por defecto porque *Sombreros* (`media 7,931 piezas/mes`) acapara todo el rango y deja a *Abanicos*, *Bolsas*, *Joyería*, *Canastos* y *Figuras* (`1,058–2,035 piezas/mes`) prácticamente del mismo morado oscuro.
- **Ancho de `85 mm` × `122 mm` y tipografía de `8.00 pt` (Tema 2, verificaciones 1 y 2):** Decidí fijar `figsize=(85.0/25.4, 122.0/25.4)` y `FONT_MIN=8.0` en `src/parte_a.py`; descarté exportar el lienzo por defecto de `6.40 × 4.80 in` a `100 dpi` porque al reducirlo a `85 mm` la letra encogía a `5.23 pt`.
- **Eje X anual con separadores blancos y columna de medias (Tema 2, verificaciones 3 y 7):** Decidí etiquetar los años (`2023`, `2024`, `2025`) con marcas cada 3 meses, líneas verticales blancas en cada enero y la media de cada categoría escrita a la derecha (`Media 2023–25 (piezas/mes)`), de modo que el color no sea la única pista.
- **Pie ético autosuficiente y exportación dual `300 dpi + PDF` (Tema 2, verificaciones 1, 9, 10 y 11):** Decidí declarar en el pie la simulación (`semilla 20261207`), los totales base HIPOTÉTICOS (`datos/dataset_becal.csv`) y la ausencia de incertidumbre estimada.

**Cuenta del tamaño de letra:** `f = 8.00 pt` (letra más pequeña: marcas de eje, barra y pie), `W = 85.0 / 25.4 = 3.3465 in`, `A = 85.0 mm` → `f_final = 8.00 × 85.0 ÷ (25.4 × 3.3465) = 8.00 pt ≥ 8 pt` (`evidencia/A_tamano_letra.txt`).

**Lo que responde a mi pregunta:** En el escenario simulado de Bécal (2023–2025), **Sombreros** lidera las ventas con una media de `7,931 piezas/mes` (`3.9×` más que *Abanicos* con `2,035 piezas/mes`) y un pico de `11,110 piezas/mes` en enero de 2023, mientras que las seis categorías comparten los mismos meses altos y bajos y el total anual cae de `202,661 piezas` (2023) a `164,087 piezas` (2025, `−19 %`).

---

## B. 3D, transformación y luz

![Figura B1. Superficie 3D escalonada desde la cámara de la tarjeta 3 (elev=15°, azim=135°) en perspectiva y exageración vertical ×1.](../salidas/B_superficie.png)

![Figura B2. Verificación de la transformación homogénea T sobre las cuatro esquinas de la rejilla 6×36.](../salidas/B_transformacion.png)

- **Cámara y superficie (verificaciones 13, 14 y 17):** Cámara en `elev = 15°`, `azim = 135°`, proyección en **perspectiva** y exageración vertical `×1` sobre una rejilla `6 categorías × 36 meses` **escalonada** (cada celda es una meseta plana de `1 × 1` sin interpolar entre categorías, para que cada cara conserve exactamente el color de su valor y no aparezcan rampas ficticias entre líneas artesanales).
- **Lo que oculta cada vista (verificación 15):** En `salidas/B_superficie.png` (`azim = 135°`), la fila más alta (`y = 0`, *Sombreros*, cuyos valores van de `5,440 piezas/mes` en `2025-01`, `x = 24`, a `11,110 piezas/mes` en `2023-01`, `x = 0`) queda al fondo y deja visibles las cinco categorías menores al frente, ocultando únicamente su propia cara frontal orientada hacia atrás. Al girar `180°` a `salidas/B_vista_opuesta.png` (`azim = 315°`), la pared alta de *Sombreros* pasa al primer plano y tapa a las otras cinco categorías (`y = 1..5`): por ejemplo, el máximo de **Abanicos** en **`(x = 2, y = 1)`** (`marzo de 2023`, **`3,029 piezas/mes`**) es visible en `B_superficie.png` y queda oculto detrás de la cresta de *Sombreros* en `B_vista_opuesta.png` (comprobado contra `evidencia/B_referencia_2D.png`).
- **Transformación:**
  - Punto máximo tomado del inventario: `P = (x = 0, y = 0)` correspondiente a *Sombreros* en `2023-01` (`11,110 piezas/mes`).
  - Matrices homogéneas `3 × 3` en orden `T = T_tras(+10, −5) · T_P · R(−30°) · T_−P`:
    - `T_−P = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]` (al coincidir `P` con el origen `(0, 0)`, `T_−P` y `T_P` son la identidad `I_3`).
    - `R(−30°) = [[0.8660254, 0.5, 0], [−0.5, 0.8660254, 0], [0, 0, 1]]` (`cos(−30°) = √3/2 ≈ 0.8660254`, `sin(−30°) = −0.5`).
    - `T_tras(+10, −5) = [[1, 0, 10], [0, 1, −5], [0, 0, 1]]`.
    - Matriz producto `T = [[0.8660254, 0.5, 10], [−0.5, 0.8660254, −5], [0, 0, 1]]`.
  - Resultados NumPy (`evidencia/B_transformacion_numpy.txt`): esquina inicial `[0, 0] → (10.000000, −5.000000)`; esquina opuesta `[35, 5] → (42.810889, −18.169873)`.
  - **Comparación manual:** la fotografía de las operaciones está en `evidencia/Hoja 2.png`. Los valores manuales deben transcribirse a `evidencia/B_manual.json` y compararse con NumPy al ejecutar `python reproducir.py`. La comparación numérica final queda pendiente hasta crear ese archivo y revisar la salida actualizada de `evidencia/B_transformacion_numpy.txt`. No se debe presentar una diferencia como verificada antes de realizar ese paso.
- **Luz que confunde:** En `salidas/B_luz_tarjeta.png` (`azimut = 135°`, `altura = 30°`) y `salidas/B_luz_opuesta.png` (`azimut = 315°`, `altura = 30°`) se señala el hundimiento local en **`x = 19, y = 0`** (*Sombreros*, `agosto de 2024`: **`6,644 piezas/mes`**, flanqueado por `9,358` en `x = 18` y `9,701` en `x = 20`, profundidad `2,714 piezas/mes`). **La iluminación que engaña es `B_luz_tarjeta.png` (`135°`, desde abajo a la derecha):** ilumina el borde izquierdo del hueco (`x = 19`) y deja en sombra su borde derecho; como el ojo asume por costumbre luz desde arriba a la izquierda (`~315°`), interpreta ese patrón (borde izquierdo claro y derecho oscuro) como una **elevación** en lugar de un hueco. Con la luz opuesta (`315°`), el borde izquierdo queda oscuro y el derecho claro, leyéndose correctamente como un **hundimiento**.
- **Especular (verificación 16):** `especular = 0.0` (`LightSource.shade` usa un modelo difuso de Lambert sin término especular con `blend_mode='soft'`). Aun sin destellos blancos, el sombreado modifica la luminosidad (que en `viridis` también codifica magnitud), por lo que los valores exactos se leen en `A_decidida.png` o `B_superficie.png` y la barra aclara «Piezas/mes (color sin sombrear)».

---

## C. Relleno y síntesis

![Figura C1. Clasificación de las 72 regiones (categoría × trimestre) por intervalos iguales y por cuantiles con sus histogramas.](../salidas/C_cortes.png)

![Figura C2. Diagrama de Sankey con el flujo medido desde los 612 registros del archivo base.](../salidas/C_sintesis.png)

- **Regiones y celdas sin dato:** `72` regiones (`categoría × trimestre`, cada una promedia `3` meses de una sola categoría, `6 × 12 = 72`), descartando bloques de `4 × 4` porque mezclaban categorías distintas (*Sombreros* con *Joyería*) en una misma media. Regiones sin dato: **`0` de `72`** (y `0` de `216` celdas en la rejilla `6 × 36`, ya que el CSV simulado no tiene faltantes; con regiones más chicas de `1 × 1 = 216` celdas seguirían siendo `0` sin dato).
- **Frase falsa en el mapa por intervalos iguales:** «Joyería, Canastos y Figuras vendieron lo mismo durante los tres años porque siempre permanecen en C1». **Número que la desmiente:** `C1` abarca de `735.3` a `2,363.4 piezas/mes` y concentra `56` de las `72` regiones (`conteos = [56, 4, 0, 5, 6, 1]`), ocultando que *Joyería* cae **`−49 %`** entre `2023-T1` (`1,660 piezas/mes`) y `2025-T1` (`851 piezas/mes`).
- **Frase falsa en el mapa por cuantiles:** «Abanicos y Bolsas (C5) venden casi lo mismo que Sombreros (C6) porque están en clases vecinas». **Número que la desmiente:** aunque los cuantiles asignan `12` regiones a cada clase (`[12, 12, 12, 12, 12, 12]`), la región trimestral más baja de *Sombreros* (`2025-T1`, **`5,970.0 piezas/mes`**) supera por **`2.2×`** a la región más alta de *Abanicos* (`2023-T1`, **`2,680.3 piezas/mes`**), pues `C6` abarca `[3,228.6, 10,504.0]` (`evidencia/C_cortes_interpretacion.json`).
- **Prueba de que cuadra (salida literal de `src/medir_flujo.py` en `evidencia/flujo_validacion.txt`):**

      PRUEBA DE QUE CUADRA (Sankey: lo que entra a cada nodo = lo que sale)
      archivo = municipios × meses: 612 = 612 -> OK
      total = válidos + faltantes: 612 = 612 -> OK
      válidos = dentro + fuera: 612 = 612 -> OK
      dentro = 2023 + 2024 + 2025: 36 = 36 -> OK
      celdas simuladas = dentro × 6 categorías: 216 = 216 -> OK
      Registros del archivo sin usar en mis figuras: 576 de 612 (94.12 %)

- **Hallazgo y número (lo que me sorprendió):** De los `612` registros (`17 municipios × 36 meses`) del archivo base `datos/dataset_becal.csv`, solo entraron al recorte **`36` registros (`5.88 %`**, Bécal en 2023–2025: `12` de Estado A · 2023, `12` de 2024 y `12` de Estado B · 2025, que al simular 6 categorías producen `216` celdas), mientras que **`576` registros (`94.12 %` del archivo, los otros 16 municipios)** nunca se usaron en las figuras.

---

## D. Animación y exportación

![Figura D1. Comparación del cuadro intermedio k=3 bajo escala fija (A+B) frente a escala libre por cuadro.](../evidencia/D_fija_vs_libre.png)

- **Estados, interpolación y escala fija:** `Estado A = 2023` y `Estado B = 2025` (matriz fija `6 categorías × 12 meses`), con `N = 6` pasos (`5` cuadros marcados como `INTERPOLADO` y `2` extremos marcados como `DATO`). La escala fija usa el rango global conjunto `A+B` de `[686.00, 11,110.00] piezas/mes`.
- **Conclusión falsa de la escala libre (verificaciones 18 y 19):** En el cuadro intermedio `k = 3` (`t = 0.500`, `INTERPOLADO`), el rango local del cuadro es `[780.00, 9,132.50] piezas/mes` frente al rango global `A+B` de `[686.00, 11,110.00] piezas/mes` (`evidencia/D_rangos_escala.json`). La escala libre pinta los `9,132.50 piezas/mes` de *Sombreros* en octubre con el amarillo máximo de `viridis`, haciendo creer que a mitad del periodo se alcanza el pico máximo de ventas, cuando en realidad equivale al `82.2 %` del máximo real de enero de 2023 (`11,110.00 piezas/mes`, una diferencia de `1,977.50 piezas/mes` respecto al máximo).
- **Cuenta de cuadros contra la duración máxima (verificación 20):** `12` cuadros de título + `7` cuadros del tween (`N = 6` pasos) + `6` cuadros de fundido + `30` cuadros de rotación `3D` (`90°` con easing cúbico de entrada `t³` aplicado solo al azimut de cámara, manteniendo el dato fijo) + `12` cuadros de cierre = `67` cuadros totales. A `15 fps`: `67 ÷ 15 = 4.467 s < 8 s` (máximo de la tarjeta 3).
- **Explicación de duración real vs. esperada:**
  - **GIF (`4.470 s` vs. `4.467 s`, `+0.003 s`):** el formato GIF guarda retardos en centésimas de segundo (`10 ms`), por lo que `1/15 s = 66.67 ms` no es exacto. La duración medida de `4.470 s` para los `67` cuadros queda `0.003 s` por encima de la duración teórica de `4.467 s`.
  - **MP4 (`4.460 s` vs. `4.467 s`, `−0.007 s`):** la medición registrada en `evidencia/D_medicion_exportacion.txt` es `4.460 s`. La diferencia respecto a los `4.467 s` esperados es de `−0.007 s`. Se conserva el valor medido por la herramienta de exportación y no se sustituye por una explicación teórica no comprobada.

| Archivo | Bytes | Cuadros | Duración esperada (s) | Duración real (s) | Colores en el cuadro k=3 | Exportación (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D_tween.gif | 391821 | 7 | 0.467 | 0.470 | 3 | 250 | 0.5391 |
| D_tween_libre.gif | 412862 | 7 | 0.467 | 0.470 | 3 | 246 | 0.5006 |
| D_final.gif | 3857384 | 67 | 4.467 | 4.470 | 3 | 254 | 11.8222 |
| D_final.mp4 | 1153415 | 67 | 4.467 | 4.460 | 3 | 3752 | 1.4681 |

**Decisión de formato (verificación 21):** Elijo `salidas/D_final.mp4` como **material suplementario** principal porque conserva `3,752` colores distintos en el cuadro `k = 3` (frente a `254` colores cuantizados en el GIF). Además, pesa `1,153,415 bytes` (aproximadamente `1.15 MB`), mientras que `D_final.gif` pesa `3,857,384 bytes` (aproximadamente `3.86 MB`); por tanto, el MP4 ocupa alrededor de `3.3×` menos espacio. Su exportación tomó `1.4681 s`, frente a `11.8222 s` del GIF, es decir, fue aproximadamente `8.1×` más rápida en esta medición. La duración medida del MP4 fue `4.460 s`, inferior al límite de `8 s`. Dejo `salidas/D_final.gif` en el **README** del repositorio porque GitHub lo reproduce automáticamente sin reproductor externo.

---

## E. Reflexión

### R1. Mi pregunta y su respuesta

La figura `salidas/A_decidida.png` responde mejor a mi pregunta porque concentra las seis categorías y los 36 meses en 85 mm usando escala logarítmica y medias escritas a la derecha. Con ella comprobé que, en el escenario simulado de Bécal, Sombreros alcanza una media de 7,931 piezas/mes (3.9× más que Abanicos con 2,035 piezas/mes) y un pico de 11,110 piezas/mes en enero de 2023, mientras que todas las categorías comparten los mismos ciclos estacionales y caen en conjunto −19 % entre 2023 (202,661 piezas) y 2025 (164,087 piezas). Quedó sin responder si estas diferencias ocurren realmente en los talleres de Bécal, ya que los repartos por categoría provienen de un modelo simulado.

### R2. La decisión que cambia la conclusión

Comparé dos clasificaciones sobre las mismas 72 regiones (categoría × trimestre) en `salidas/C_cortes.png`: intervalos iguales contra cuantiles. Con intervalos iguales, 56 de 72 regiones caen en C1, lo que llevaría a concluir falsamente que las categorías menores no cambian entre 2023 y 2025 (cuando Joyería cae −49 %). Con cuantiles se asignan exactamente 12 regiones por clase, sugiriendo que Abanicos y Bolsas (C5) venden casi como Sombreros (C6), aunque el mínimo trimestral de Sombreros (5,970 piezas/mes) supera 2.2× al máximo de Abanicos (2,680 piezas/mes). Para mi pregunta, los cuantiles son más útiles para distinguir variación interna, siempre acompañados de sus histogramas de cortes y sin interpretar clases vecinas como cantidades equivalentes.

### R3. Lo que mi dato no me dejó hacer

El inventario en `evidencia/inventario.txt` mostró que `datos/dataset_becal.csv` tiene 612 registros municipales etiquetados como HIPOTÉTICO, sin mediciones reales por artesanía ni intervalos de error. Por esta limitación no pude calcular intervalos de confianza, dibujar barras de error ni afirmar qué producto se vende más en la realidad. Esta restricción cambió dos decisiones de diseño: primero, en `salidas/C_sintesis.png` construí el Sankey desde los 612 registros del archivo base para mostrar con transparencia que 576 registros (94.12 %, los otros 16 municipios) quedaron fuera del recorte; segundo, declaré explícitamente SIMULADO e HIPOTÉTICO en títulos y pies de todas las figuras.

### R4. La opción por defecto que habría fallado

La llamada por defecto `plt.pcolormesh(Z)` en `salidas/A_por_defecto.png` exporta un lienzo de 6.40 × 4.80 in a 100 dpi con índices crudos (0–36 y 0–6), sin barra de color y en escala lineal. Al reducir esa figura a los 85 mm de la tarjeta 3, la letra encoge a 5.23 pt (incumpliendo el mínimo de 8 pt) y la escala lineal aplasta cinco de las seis filas en el mismo morado oscuro porque Sombreros (7,931 piezas/mes) domina todo el rango. En `src/parte_a.py` fijé `figsize=(85/25.4, 122/25.4)`, tipografía de 8.00 pt reales, escala logarítmica (`LogNorm`) y columna de medias, haciendo legibles las seis categorías.

---


## Bitácora de decisiones

| Hora | Parte | Decisión | Alternativa descartada | Por qué | Commit |
| --- | --- | --- | --- | --- | --- |
| 10:20 | Arranque | Fijar tarjeta 3, recorte Bécal 2023–2025 e inventario en `evidencia/inventario.txt` | Usar datos sin inventariar o modificar `dataset_becal.csv` | Conservar intacta la fuente base y medir rangos y faltantes | [hash] |
| 10:20 | A | Sustituir `jet` por `viridis` y fijar `85 × 122 mm` con letra `8.00 pt` | Aplicar `jet` literalmente como indica la tarjeta 3 | Cumplir verificaciones 1, 2 y 6 (uniformidad perceptual y legibilidad) | [hash] |
| 10:20 | A | Aplicar escala logarítmica (`LogNorm`) y columna de medias a la derecha | Escala lineal por defecto | En lineal 5 de 6 filas quedan en el mismo tono morado oscuro | [hash] |
| 10:20 | B | Usar superficie escalonada sin interpolar y comparar `azim=135°` vs. `315°` | `plot_surface` interpolada y una sola vista 3D | Evitar promedios de color falsos y detectar qué oculta Sombreros | [hash] |
| 10:20 | B | Aplicar `T = T_tras(+10,−5)·T_P·R(−30°)·T_−P` y relieve en planta con `especular=0` | Brillo especular activo o luz solo sobre malla 3D | Localizar con coordenadas el hueco `x=19, y=0` sin reflejos blancos | [hash] |
| 10:20 | C | Agrupar en `72` regiones (`categoría × trimestre`) y construir Sankey desde `612` filas | Bloques de `4 × 4` y Sankey solo sobre `216` filas simuladas | No mezclar categorías y evidenciar el `94.12 %` del archivo no usado | [hash] |
| 10:20 | D | Crear tween con escala fija `A+B` y retardos GIF medidos de `70/60/70 ms` (`67` cuadros, `15 fps`) | Escala libre por cuadro y retardos fijos de `70 ms` | Evitar falsa estabilidad cromática y mantener la duración medida dentro del límite | [hash] |
| 10:20 | D/E | Elegir `D_final.mp4` como suplementario y dejar `D_final.gif` en README | Entregar solo GIF de mayor tamaño | MP4 conserva `3,752` colores en `1.15 MB` y su exportación fue aproximadamente `8.1×` más rápida en la medición registrada | a597750 |

---

## Reproducibilidad

>] Ejecutando src/validar_salidas.py
AUDITORÍA DE FIGURAS
salidas/A_decidida.png: 1003×1440 px; 300.0×300.0 dpi; grises distintos=256
salidas/A_antes_despues.png: 3300×1860 px; 300.0×300.0 dpi; grises distintos=256
salidas/B_superficie.png: 3099×1868 px; 300.0×300.0 dpi; grises distintos=256
salidas/B_vista_opuesta.png: 3099×1868 px; 300.0×300.0 dpi; grises distintos=256
salidas/B_transformacion.png: 2588×1670 px; 300.0×300.0 dpi; grises distintos=256
salidas/B_luz_tarjeta.png: 3300×1380 px; 300.0×300.0 dpi; grises distintos=256
salidas/B_luz_opuesta.png: 3300×1380 px; 300.0×300.0 dpi; grises distintos=256
salidas/C_cortes.png: 4800×2850 px; 300.0×300.0 dpi; grises distintos=256
salidas/C_sintesis.png: 3300×1800 px; 300.0×300.0 dpi; grises distintos=256
evidencia/B_referencia_2D.png: 3071×1429 px; 300.0×300.0 dpi; grises distintos=256
evidencia/D_fija_vs_libre.png: 4345×1619 px; 300.0×300.0 dpi; grises distintos=256
OK: todas las figuras raster finales cumplen 300 dpi y A_decidida mide 85 mm.
Copias en escala de grises guardadas en evidencia/auditoria_grises/.

========================================================================
REPRODUCCIÓN COMPLETA: datos, inventario, partes A–D y mediciones.
Entorno utilizado: .venv
========================================================================

## Declaración de autoría

Declaro que revisé el contenido de este trabajo práctico y que puedo explicar las decisiones de diseño, los procedimientos de análisis y el funcionamiento del código que presento.
**Recursos consultados:** apuntes de clase SCC-1010 (Tema 2), documentación oficial de Matplotlib, NumPy, Pandas, Pillow, imageio-ffmpeg y ReportLab.

**Nombre y matrícula:** Rider Jesús Tzuc Canto · 9602
