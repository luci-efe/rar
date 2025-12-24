"""Chart generation module for ransomware report visualizations."""

import io
import base64
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server use
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import OUTPUT_DIR

# Color palette for charts (professional blue tones)
COLORS = {
    'primary': '#2c3e50',
    'secondary': '#3498db',
    'accent': '#e74c3c',
    'gradient': [
        '#1a5276', '#1f618d', '#2874a6', '#2e86c1', '#3498db',
        '#5dade2', '#85c1e9', '#aed6f1', '#d4e6f1', '#eaf2f8'
    ],
    'multi': [
        '#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6',
        '#1abc9c', '#e67e22', '#34495e', '#16a085', '#c0392b',
        '#2980b9', '#27ae60', '#d35400', '#8e44ad', '#17a589'
    ]
}

# Spanish month names
MONTHS_ES = {
    1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
    5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
    9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
}


def setup_chart_style():
    """Setup consistent chart styling."""
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.size'] = 10
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['axes.titleweight'] = 'bold'
    plt.rcParams['axes.labelsize'] = 11
    plt.rcParams['xtick.labelsize'] = 9
    plt.rcParams['ytick.labelsize'] = 9
    plt.rcParams['figure.facecolor'] = 'white'
    plt.rcParams['axes.facecolor'] = 'white'
    plt.rcParams['axes.edgecolor'] = '#cccccc'
    plt.rcParams['axes.grid'] = True
    plt.rcParams['grid.alpha'] = 0.3
    plt.rcParams['grid.linestyle'] = '-'


def fig_to_base64(fig) -> str:
    """Convert matplotlib figure to base64 string for HTML embedding."""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    buf.close()
    plt.close(fig)
    return f"data:image/png;base64,{img_base64}"


def save_chart(fig, filename: str) -> Path:
    """Save chart to output directory."""
    output_path = OUTPUT_DIR / filename
    fig.savefig(output_path, format='png', dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close(fig)
    return output_path


def generate_group_chart(
    group_data: pd.DataFrame,
    title: str = "Ataques de ransomware por grupo",
    top_n: int = 15
) -> Tuple[str, Path]:
    """
    Generate horizontal bar chart for attacks by ransomware group.

    Args:
        group_data: DataFrame with columns ['Grupo', 'No. de Ataques']
        title: Chart title
        top_n: Number of top groups to show

    Returns:
        Tuple of (base64 image string, saved file path)
    """
    setup_chart_style()

    # Get top N groups
    df = group_data.head(top_n).copy()
    df = df.iloc[::-1]  # Reverse for horizontal bar chart (highest at top)

    fig, ax = plt.subplots(figsize=(10, max(6, len(df) * 0.4)))

    # Create gradient colors based on values
    max_val = df['No. de Ataques'].max()
    colors = [plt.cm.Blues(0.3 + 0.7 * (v / max_val)) for v in df['No. de Ataques']]

    bars = ax.barh(df['Grupo'], df['No. de Ataques'], color=colors, edgecolor='none')

    # Add value labels on bars
    for bar, value in zip(bars, df['No. de Ataques']):
        width = bar.get_width()
        ax.text(width + max_val * 0.02, bar.get_y() + bar.get_height()/2,
                f'{int(value)}', ha='left', va='center', fontsize=9, fontweight='bold')

    ax.set_xlabel('Número de Ataques')
    ax.set_title(title, pad=20)
    ax.set_xlim(0, max_val * 1.15)

    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()

    # Save and return
    filepath = save_chart(fig, 'chart_grupos.png')

    # Regenerate for base64
    fig, ax = plt.subplots(figsize=(10, max(6, len(df) * 0.4)))
    bars = ax.barh(df['Grupo'], df['No. de Ataques'], color=colors, edgecolor='none')
    for bar, value in zip(bars, df['No. de Ataques']):
        width = bar.get_width()
        ax.text(width + max_val * 0.02, bar.get_y() + bar.get_height()/2,
                f'{int(value)}', ha='left', va='center', fontsize=9, fontweight='bold')
    ax.set_xlabel('Número de Ataques')
    ax.set_title(title, pad=20)
    ax.set_xlim(0, max_val * 1.15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()

    base64_img = fig_to_base64(fig)

    return base64_img, filepath


def generate_country_chart(
    country_data: pd.DataFrame,
    title: str = "Ataques de ransomware por país",
    top_n: int = 15
) -> Tuple[str, Path]:
    """
    Generate horizontal bar chart for attacks by country.

    Args:
        country_data: DataFrame with columns ['País', 'No. de Ataques']
        title: Chart title
        top_n: Number of top countries to show

    Returns:
        Tuple of (base64 image string, saved file path)
    """
    setup_chart_style()

    df = country_data.head(top_n).copy()
    df = df.iloc[::-1]

    fig, ax = plt.subplots(figsize=(10, max(6, len(df) * 0.4)))

    max_val = df['No. de Ataques'].max()
    colors = [plt.cm.Greens(0.3 + 0.7 * (v / max_val)) for v in df['No. de Ataques']]

    bars = ax.barh(df['País'], df['No. de Ataques'], color=colors, edgecolor='none')

    for bar, value in zip(bars, df['No. de Ataques']):
        width = bar.get_width()
        ax.text(width + max_val * 0.02, bar.get_y() + bar.get_height()/2,
                f'{int(value)}', ha='left', va='center', fontsize=9, fontweight='bold')

    ax.set_xlabel('Número de Ataques')
    ax.set_title(title, pad=20)
    ax.set_xlim(0, max_val * 1.15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()

    filepath = save_chart(fig, 'chart_paises.png')

    # Regenerate for base64
    fig, ax = plt.subplots(figsize=(10, max(6, len(df) * 0.4)))
    bars = ax.barh(df['País'], df['No. de Ataques'], color=colors, edgecolor='none')
    for bar, value in zip(bars, df['No. de Ataques']):
        width = bar.get_width()
        ax.text(width + max_val * 0.02, bar.get_y() + bar.get_height()/2,
                f'{int(value)}', ha='left', va='center', fontsize=9, fontweight='bold')
    ax.set_xlabel('Número de Ataques')
    ax.set_title(title, pad=20)
    ax.set_xlim(0, max_val * 1.15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()

    base64_img = fig_to_base64(fig)

    return base64_img, filepath


def generate_sector_chart(
    sector_data: pd.DataFrame,
    title: str = "Sectores afectados",
    top_n: int = 12
) -> Tuple[str, Path]:
    """
    Generate pie chart for attacks by sector.

    Args:
        sector_data: DataFrame with columns ['Sector', 'No. de Ataques']
        title: Chart title
        top_n: Number of top sectors to show (rest grouped as "Otros")

    Returns:
        Tuple of (base64 image string, saved file path)
    """
    setup_chart_style()

    df = sector_data.head(top_n).copy()

    # If there are more sectors, group them as "Otros"
    if len(sector_data) > top_n:
        otros_count = sector_data.iloc[top_n:]['No. de Ataques'].sum()
        otros_row = pd.DataFrame({'Sector': ['Otros'], 'No. de Ataques': [otros_count]})
        df = pd.concat([df, otros_row], ignore_index=True)

    fig, ax = plt.subplots(figsize=(10, 8))

    colors = plt.cm.Set3(range(len(df)))

    wedges, texts, autotexts = ax.pie(
        df['No. de Ataques'],
        labels=None,
        autopct=lambda pct: f'{pct:.1f}%' if pct > 3 else '',
        colors=colors,
        startangle=90,
        pctdistance=0.75
    )

    # Style the percentage labels
    for autotext in autotexts:
        autotext.set_fontsize(9)
        autotext.set_fontweight('bold')

    # Add legend
    legend_labels = [f'{row["Sector"]} ({row["No. de Ataques"]})'
                     for _, row in df.iterrows()]
    ax.legend(wedges, legend_labels, title="Sectores", loc="center left",
              bbox_to_anchor=(1, 0, 0.5, 1), fontsize=9)

    ax.set_title(title, pad=20)

    plt.tight_layout()

    filepath = save_chart(fig, 'chart_sectores.png')

    # Regenerate for base64
    fig, ax = plt.subplots(figsize=(10, 8))
    wedges, texts, autotexts = ax.pie(
        df['No. de Ataques'], labels=None,
        autopct=lambda pct: f'{pct:.1f}%' if pct > 3 else '',
        colors=colors, startangle=90, pctdistance=0.75
    )
    for autotext in autotexts:
        autotext.set_fontsize(9)
        autotext.set_fontweight('bold')
    ax.legend(wedges, legend_labels, title="Sectores", loc="center left",
              bbox_to_anchor=(1, 0, 0.5, 1), fontsize=9)
    ax.set_title(title, pad=20)
    plt.tight_layout()

    base64_img = fig_to_base64(fig)

    return base64_img, filepath


def generate_sector_bar_chart(
    sector_data: pd.DataFrame,
    title: str = "Sectores afectados",
    top_n: int = 15
) -> Tuple[str, Path]:
    """
    Generate horizontal bar chart for attacks by sector (alternative to pie).

    Args:
        sector_data: DataFrame with columns ['Sector', 'No. de Ataques']
        title: Chart title
        top_n: Number of top sectors to show

    Returns:
        Tuple of (base64 image string, saved file path)
    """
    setup_chart_style()

    df = sector_data.head(top_n).copy()
    df = df.iloc[::-1]

    fig, ax = plt.subplots(figsize=(10, max(6, len(df) * 0.4)))

    max_val = df['No. de Ataques'].max()
    colors = [plt.cm.Oranges(0.3 + 0.7 * (v / max_val)) for v in df['No. de Ataques']]

    bars = ax.barh(df['Sector'], df['No. de Ataques'], color=colors, edgecolor='none')

    for bar, value in zip(bars, df['No. de Ataques']):
        width = bar.get_width()
        ax.text(width + max_val * 0.02, bar.get_y() + bar.get_height()/2,
                f'{int(value)}', ha='left', va='center', fontsize=9, fontweight='bold')

    ax.set_xlabel('Número de Ataques')
    ax.set_title(title, pad=20)
    ax.set_xlim(0, max_val * 1.15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()

    filepath = save_chart(fig, 'chart_sectores_bar.png')

    # Regenerate for base64
    fig, ax = plt.subplots(figsize=(10, max(6, len(df) * 0.4)))
    bars = ax.barh(df['Sector'], df['No. de Ataques'], color=colors, edgecolor='none')
    for bar, value in zip(bars, df['No. de Ataques']):
        width = bar.get_width()
        ax.text(width + max_val * 0.02, bar.get_y() + bar.get_height()/2,
                f'{int(value)}', ha='left', va='center', fontsize=9, fontweight='bold')
    ax.set_xlabel('Número de Ataques')
    ax.set_title(title, pad=20)
    ax.set_xlim(0, max_val * 1.15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()

    base64_img = fig_to_base64(fig)

    return base64_img, filepath


def generate_all_charts(
    group_data: pd.DataFrame,
    country_data: pd.DataFrame,
    sector_data: pd.DataFrame,
    date_range: str = ""
) -> Dict[str, Dict]:
    """
    Generate all report charts.

    Args:
        group_data: DataFrame with group attack counts
        country_data: DataFrame with country attack counts
        sector_data: DataFrame with sector attack counts
        date_range: Date range string for titles (e.g., "10 al 16 de diciembre")

    Returns:
        Dictionary with chart names mapped to {base64, filepath}
    """
    title_suffix = f" - {date_range}" if date_range else ""

    charts = {}

    # Group chart
    base64_img, filepath = generate_group_chart(
        group_data,
        title=f"Ataques de ransomware por grupo{title_suffix}"
    )
    charts['grupos'] = {'base64': base64_img, 'filepath': str(filepath)}

    # Country chart
    base64_img, filepath = generate_country_chart(
        country_data,
        title=f"Ataques de ransomware por país{title_suffix}"
    )
    charts['paises'] = {'base64': base64_img, 'filepath': str(filepath)}

    # Sector pie chart
    base64_img, filepath = generate_sector_chart(
        sector_data,
        title=f"Sectores afectados{title_suffix}"
    )
    charts['sectores_pie'] = {'base64': base64_img, 'filepath': str(filepath)}

    # Sector bar chart (alternative)
    base64_img, filepath = generate_sector_bar_chart(
        sector_data,
        title=f"Sectores afectados{title_suffix}"
    )
    charts['sectores_bar'] = {'base64': base64_img, 'filepath': str(filepath)}

    return charts


if __name__ == "__main__":
    # Test chart generation
    print("Testing chart generation...")

    # Sample data
    group_df = pd.DataFrame({
        'Grupo': ['qilin', 'sinobi', 'safepay', 'akira', 'play', 'lockbit3'],
        'No. de Ataques': [34, 17, 13, 11, 8, 6]
    })

    country_df = pd.DataFrame({
        'País': ['EE.UU', 'Alemania', 'Reino Unido', 'Francia', 'Italia', 'España'],
        'No. de Ataques': [78, 12, 8, 7, 6, 5]
    })

    sector_df = pd.DataFrame({
        'Sector': ['Desconocido', 'Fabricación', 'Construcción', 'Servicios', 'Tecnologías'],
        'No. de Ataques': [25, 15, 12, 10, 8]
    })

    charts = generate_all_charts(group_df, country_df, sector_df, "10 al 16 de diciembre")

    print(f"Generated {len(charts)} charts:")
    for name, data in charts.items():
        print(f"  - {name}: {data['filepath']}")

    print("\nChart generation complete!")
