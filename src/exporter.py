"""Export module for generating Excel and CSV files from report data."""

import os
from datetime import datetime, date
from pathlib import Path
from typing import Dict, Optional, List
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import OUTPUT_DIR


def sanitize_filename(name: str) -> str:
    """Sanitize a string for use as a filename."""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    return name


def generate_report_filename(
    start_date: date,
    end_date: date,
    extension: str = "xlsx"
) -> str:
    """
    Generate a filename for the report based on date range.

    Args:
        start_date: Start date of the report period
        end_date: End date of the report period
        extension: File extension (xlsx, csv)

    Returns:
        Filename string
    """
    start_str = start_date.strftime("%d%m%y")
    end_str = end_date.strftime("%d%m%y")
    return f"Reporte_{start_str}_{end_str}.{extension}"


def export_to_excel(
    tables: Dict[str, pd.DataFrame],
    filename: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> Path:
    """
    Export multiple tables to a single Excel file with multiple sheets.

    Args:
        tables: Dictionary mapping sheet names to DataFrames
        filename: Optional filename (auto-generated if not provided)
        start_date: Start date for auto-generated filename
        end_date: End date for auto-generated filename

    Returns:
        Path to the generated Excel file
    """
    if filename is None:
        if start_date and end_date:
            filename = generate_report_filename(start_date, end_date, "xlsx")
        else:
            filename = f"Reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    output_path = OUTPUT_DIR / filename

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for sheet_name, df in tables.items():
            # Sanitize sheet name (max 31 chars, no special chars)
            safe_name = sanitize_filename(sheet_name)[:31]
            df.to_excel(writer, sheet_name=safe_name, index=False)

    return output_path


def export_to_csv(
    df: pd.DataFrame,
    filename: str,
    output_dir: Optional[Path] = None
) -> Path:
    """
    Export a single DataFrame to CSV.

    Args:
        df: DataFrame to export
        filename: Filename for the CSV
        output_dir: Optional output directory (defaults to OUTPUT_DIR)

    Returns:
        Path to the generated CSV file
    """
    if output_dir is None:
        output_dir = OUTPUT_DIR

    output_path = output_dir / filename
    df.to_csv(output_path, index=False, encoding='utf-8-sig')  # utf-8-sig for Excel compatibility

    return output_path


def export_all_tables_to_csv(
    tables: Dict[str, pd.DataFrame],
    prefix: str = "reporte"
) -> List[Path]:
    """
    Export all tables to individual CSV files.

    Args:
        tables: Dictionary mapping table names to DataFrames
        prefix: Prefix for filenames

    Returns:
        List of paths to generated CSV files
    """
    paths = []

    for name, df in tables.items():
        safe_name = sanitize_filename(name)
        filename = f"{prefix}_{safe_name}.csv"
        path = export_to_csv(df, filename)
        paths.append(path)

    return paths


def export_cinepolis_data(
    cinepolis_data: Dict,
    year: int = 2025
) -> Path:
    """
    Export Cinépolis country tracking data to Excel.

    Args:
        cinepolis_data: Data from get_all_cinepolis_data()
        year: Year for the filename

    Returns:
        Path to the generated Excel file
    """
    filename = f"Cinepolis_Paises_{year}.xlsx"
    output_path = OUTPUT_DIR / filename

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for region, region_data in cinepolis_data.items():
            if not region_data.get('countries'):
                continue

            for country, country_data in region_data['countries'].items():
                # Write summary table for each country
                summary_df = country_data['summary']
                if not summary_df.empty:
                    # Add header rows like in the reference
                    header_df = pd.DataFrame({
                        'Grupo': [f"{country_data['groups']} grupos", 'Grupo'],
                        'No. de ataques': [f"{country_data['total']} ataques", 'No. de ataques']
                    })

                    combined_df = pd.concat([header_df, summary_df], ignore_index=True)
                    combined_df.columns = [country, country]

                    safe_name = sanitize_filename(country)[:31]
                    combined_df.to_excel(writer, sheet_name=safe_name, index=False)

    return output_path


def export_mexican_attacks(
    mexican_df: pd.DataFrame,
    year: int = 2025
) -> Path:
    """
    Export Mexican attacks to Excel.

    Args:
        mexican_df: DataFrame with Mexican attacks
        year: Year for the filename

    Returns:
        Path to the generated Excel file
    """
    filename = f"Ataques_Mexico_{year}.xlsx"
    output_path = OUTPUT_DIR / filename

    mexican_df.to_excel(output_path, index=False, sheet_name='Ataques México')

    return output_path


def generate_html_table(df: pd.DataFrame, table_id: str = "data-table") -> str:
    """
    Generate an HTML table from a DataFrame.

    Args:
        df: DataFrame to convert
        table_id: ID attribute for the table element

    Returns:
        HTML string
    """
    html = df.to_html(
        index=False,
        classes=['table', 'table-striped', 'table-bordered'],
        table_id=table_id,
        escape=False
    )
    return html


def generate_copyable_text_table(df: pd.DataFrame, separator: str = "\t") -> str:
    """
    Generate a tab-separated text table for easy copy-paste to Word/Excel.

    Args:
        df: DataFrame to convert
        separator: Column separator (default tab)

    Returns:
        Text string
    """
    lines = [separator.join(str(col) for col in df.columns)]

    for _, row in df.iterrows():
        lines.append(separator.join(str(val) if pd.notna(val) else '' for val in row))

    return '\n'.join(lines)


def export_word_compatible_tables(
    tables: Dict[str, pd.DataFrame],
    start_date: date,
    end_date: date
) -> Dict[str, str]:
    """
    Generate text tables optimized for pasting into Word.

    Args:
        tables: Dictionary of DataFrames
        start_date: Report start date
        end_date: Report end date

    Returns:
        Dictionary mapping table names to tab-separated text
    """
    return {
        name: generate_copyable_text_table(df)
        for name, df in tables.items()
    }


if __name__ == "__main__":
    # Test exports
    print("Testing export module...")

    # Create sample data
    sample_tables = {
        'datos presentables': pd.DataFrame({
            'Fecha': ['2025-12-16', '2025-12-15'],
            'Victima': ['Company A', 'Company B'],
            'Grupo': ['qilin', 'sinobi'],
            'Sector': ['Servicios', 'Fabricación'],
            'País': ['EE.UU', 'Alemania'],
        }),
        'por grupo': pd.DataFrame({
            'Grupo': ['qilin', 'sinobi'],
            'No. de Ataques': [10, 5]
        }),
    }

    # Test Excel export
    from datetime import date
    path = export_to_excel(
        sample_tables,
        start_date=date(2025, 12, 10),
        end_date=date(2025, 12, 16)
    )
    print(f"Excel exported to: {path}")

    # Test CSV export
    csv_paths = export_all_tables_to_csv(sample_tables, "test")
    print(f"CSVs exported to: {csv_paths}")

    # Test HTML generation
    html = generate_html_table(sample_tables['por grupo'])
    print(f"\nHTML table preview:\n{html[:200]}...")
