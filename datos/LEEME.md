# Datos incluidos

## `dataset_becal.csv`
Archivo base recibido. Tiene 612 registros (17 municipios × 36 meses) y 13 columnas. El propio campo `origen` separa cifras municipales HIPOTÉTICAS de columnas nacionales que etiqueta como REAL INEGI. No se debe usar el conjunto municipal como medición observada. La copia se conserva sin alterar.

## `dataset_becal_categorias_simulado.csv`
Archivo generado por `src/generar_dataset.py`. Contiene 216 registros (Bécal × 36 meses × 6 categorías). Todas las cantidades por categoría, participaciones, precios e ingresos son SIMULADOS. Los totales mensuales de producción y ventas se distribuyen para conservar exactamente los totales municipales HIPOTÉTICOS del archivo base. La semilla de simulación está escrita en el CSV y el generador.

Las categorías son un esquema de modelado para este ejercicio; sus participaciones y factores estacionales/precio no son estadísticas oficiales ni registros comerciales observados. No concluir que una categoría domina las ventas reales.

## Limitaciones de procedencia
El CSV base no incluye en sí mismo una URL, identificador de tabla, ficha técnica o notas metodológicas completas de la serie nacional INEGI. Antes de citar una serie nacional como fuente oficial en el reporte, completar la referencia verificable a partir del documento o enlace original del proyecto.

## SHA-256 de los archivos incluidos

- `dataset_becal.csv`: `e48c41118b514aa38c49fa6eea32460b3e5830a87ad712534ac594dc9e443cfb`
- `dataset_becal_categorias_simulado.csv` (salida de la semilla 20261207): `aed54dad02a8aaff14f686a7e72695053cd81db845da3c305aae4b8b6b4b4bf0`

## Regenerar
Desde la raíz del repositorio:

```bash
python src/generar_dataset.py
```


## Limitación adicional
Producción y ventas se distribuyen por separado para conservar los dos totales base. No se modelan existencias iniciales, inventario acumulado, devoluciones ni rezagos; por ello, una categoría puede presentar ventas mensuales simuladas superiores a su producción mensual simulada sin que el modelo represente el movimiento de inventario.
