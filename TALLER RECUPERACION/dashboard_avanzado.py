
#!/usr/bin/env python3
"""Advanced dashboard generator for sales_data_2024.csv

Features:
- CLI interface (output names, top-N, dpi)
- Input validation and helpful error messages
- Modular functions for each plot (bar, pie, line, top-N)
- Saves PNG and SVG, and exports a small summary JSON with metrics
- Simple logging to console
"""
import argparse
import sys
import os
import json
import logging
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd

LOG = logging.getLogger(__name__)

def setup_logging(verbose: bool):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='[%(levelname)s] %(message)s'
    )

def read_data(csv_path: str) -> pd.DataFrame:
    if not os.path.exists(csv_path):
        LOG.error("CSV file not found: %s", csv_path)
        raise FileNotFoundError(csv_path)
    df = pd.read_csv(csv_path)
    # Basic validation
    expected_cols = {'Date', 'Product', 'Region', 'Sales', 'Quantity'}
    missing = expected_cols - set(df.columns)
    if missing:
        LOG.error("CSV is missing required columns: %s", missing)
        raise ValueError(f"Missing columns: {missing}")
    # Ensure types
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    if df['Date'].isna().any():
        LOG.warning("Some Date values could not be parsed and will be dropped")
        df = df.dropna(subset=['Date'])
    df['Sales'] = pd.to_numeric(df['Sales'], errors='coerce').fillna(0)
    df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce').fillna(0).astype(int)
    return df

def ventas_por_producto(df: pd.DataFrame) -> pd.Series:
    return df.groupby('Product')['Sales'].sum().sort_values(ascending=False)

def ventas_por_region(df: pd.DataFrame) -> pd.Series:
    return df.groupby('Region')['Sales'].sum().sort_values(ascending=False)

def ventas_diarias(df: pd.DataFrame) -> pd.Series:
    return df.groupby('Date')['Sales'].sum().sort_index()

def top_n_productos(series: pd.Series, n: int):
    return series.nlargest(n)

def create_dashboard(df: pd.DataFrame, output_prefix: str, top_n: int = 5, dpi: int =150):
    # Aggregates
    prod = ventas_por_producto(df)
    reg = ventas_por_region(df)
    dias = ventas_diarias(df)
    topn = top_n_productos(prod, top_n)

    # Figure
    fig = plt.figure(figsize=(16, 9))
    fig.suptitle(f'Dashboard de Ventas  - {datetime.now().strftime("%Y-%m-%d")}',
                 fontsize=18, fontweight='bold', color='#0B3954')

    ax1 = plt.subplot(2, 2, 1)
    ax1.bar(range(len(prod)), prod.values, color='#33658A')
    ax1.set_xticks(range(len(prod)))
    ax1.set_xticklabels(prod.index, rotation=45, ha='right')
    ax1.set_title('Ventas por Producto (total)')
    ax1.set_ylabel('Ventas ($)')

    ax2 = plt.subplot(2, 2, 2)
    colors = ['#FF6B6B', '#4ECDC4', '#556270', '#C7F464', '#FFA07A']
    ax2.pie(reg.values, labels=reg.index, autopct='%1.1f%%', colors=colors, startangle=140)
    ax2.set_title('Distribución de Ventas por Región')

    ax3 = plt.subplot(2, 2, 3)
    ax3.plot(dias.index, dias.values, marker='o', linewidth=2, markersize=4, color='#F6AE2D')
    ax3.set_title('Tendencia diaria de ventas')
    ax3.set_xlabel('Fecha')
    ax3.set_ylabel('Ventas ($)')
    ax3.grid(alpha=0.25)
    for label in ax3.get_xticklabels():
        label.set_rotation(45)
        label.set_ha('right')

    ax4 = plt.subplot(2, 2, 4)
    ax4.barh(range(len(topn)), topn.values, color='#2E8B57')
    ax4.set_yticks(range(len(topn)))
    ax4.set_yticklabels(topn.index)
    ax4.set_title(f'Top {top_n} Productos')
    ax4.set_xlabel('Ventas ($)')

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])

    png_path = f"{output_prefix}.png"
    svg_path = f"{output_prefix}.svg"
    plt.savefig(png_path, dpi=dpi, bbox_inches='tight')
    plt.savefig(svg_path, dpi=dpi, bbox_inches='tight')
    LOG.info("Saved dashboard: %s and %s", png_path, svg_path)
    plt.close(fig)

    # Summary metrics
    summary = {
        'generated_at': datetime.now().isoformat(),
        'records': int(len(df)),
        'total_sales': float(df['Sales'].sum()),
        'total_quantity': int(df['Quantity'].sum()),
        'top_products': topn.reset_index().rename(columns={'Product':'product','Sales':'sales'}).to_dict(orient='records')
    }
    with open(f"{output_prefix}_summary.json", 'w') as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    LOG.info("Saved summary JSON: %s", f"{output_prefix}_summary.json")
    return png_path, svg_path, f"{output_prefix}_summary.json"

def parse_args(argv):
    p = argparse.ArgumentParser(description='Generador avanzado de dashboard de ventas')
    p.add_argument('--csv', default='sales_data_2024.csv', help='Ruta al CSV de ventas')
    p.add_argument('--out', default='dashboard_avanzado', help='Prefijo de archivos de salida')
    p.add_argument('--top', type=int, default=5, help='Número de productos para el Top-N')
    p.add_argument('--dpi', type=int, default=150, help='DPI para las imágenes de salida')
    p.add_argument('--verbose', action='store_true', help='Activar modo verbose (debug)')
    return p.parse_args(argv)

def main(argv):
    args = parse_args(argv)
    setup_logging(args.verbose)
    LOG.info('Reading data from %s', args.csv)
    df = read_data(args.csv)
    LOG.info('Data loaded: %d records', len(df))
    try:
        out_files = create_dashboard(df, args.out, args.top, args.dpi)
        LOG.info('Dashboard created: %s', out_files)
    except Exception as e:
        LOG.exception('Failed to create dashboard: %s', e)
        sys.exit(1)

if __name__ == '__main__':
    main(sys.argv[1:])
