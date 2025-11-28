
# Proyecto: Dashboard de Ventas 2024 (Versión Completa)

## Descripción
Este repositorio contiene un script avanzado que genera un dashboard con 4 visualizaciones
a partir del archivo `sales_data_2024.csv`. El proyecto incluye opciones de línea de comandos,
validación básica del CSV, exportación de imágenes (PNG y SVG) y un resumen JSON con métricas.

## Contenido del ZIP
- `dashboard_avanzado.py` : Script principal (CLI).
- `sales_data_2024.csv`  : Datos de ventas (provistos).
- `README.md`            : Este documento.
- `requirements.txt`     : Librerías necesarias.
- `run.sh`               : Script de ejecución rápida.
- `LICENSE`              : Licencia MIT.

## Requisitos
- Python 3.8+
- pandas
- matplotlib

Instalar dependencias:
```
pip install -r requirements.txt
```

## Uso
Ejecución básica:
```
python dashboard_avanzado.py --csv sales_data_2024.csv --out mi_dashboard --top 5
```
Opciones:
- `--csv` : Ruta al CSV (por defecto `sales_data_2024.csv`)
- `--out` : Prefijo de salida (por defecto `dashboard_avanzado`)
- `--top` : Top-N productos (por defecto 5)
- `--dpi` : DPI para imágenes (por defecto 150)
- `--verbose` : Modo verbose (muestra logs)

Resultado:
- `mi_dashboard.png`
- `mi_dashboard.svg`
- `mi_dashboard_summary.json`

## Notas
- El script realiza validaciones mínimas; asegúrate de que las columnas
  `Date, Product, Region, Sales, Quantity` existan en el CSV.
