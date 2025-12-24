"""Data processing module for generating report tables."""

from typing import List, Dict, Tuple
from collections import Counter
import pandas as pd

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.translator import translate_country, translate_sector, translate_description


def generate_raw_data_table(attacks: List[Dict]) -> pd.DataFrame:
    """
    Generate the raw data table (Sheet "Sheet" equivalent).

    Contains original data plus translation columns.

    Args:
        attacks: List of attack dictionaries

    Returns:
        DataFrame with raw data and translation columns
    """
    rows = []

    for attack in attacks:
        # Translate fields
        country_es = translate_country(attack.get('country', ''))
        sector_es = translate_sector(attack.get('work_sector', ''))
        description_es = translate_description(attack.get('description', ''))

        rows.append({
            'Fecha': attack.get('date', ''),
            'Victima': attack.get('victim', ''),
            'Grupo': attack.get('gang', ''),
            'Pais': attack.get('country', ''),
            'Sector': attack.get('work_sector', ''),
            'Sitio web': attack.get('website', ''),
            'Hash': attack.get('hash', ''),
            'Descripción': attack.get('description', ''),
            'País Español': country_es,
            'Sector Español': sector_es,
            'Descripción Español': description_es,
        })

    return pd.DataFrame(rows)


def generate_presentable_data(attacks: List[Dict]) -> pd.DataFrame:
    """
    Generate the presentable data table (Sheet "datos presentables" equivalent).

    Contains clean Spanish data ready for reports.

    Args:
        attacks: List of attack dictionaries

    Returns:
        DataFrame with presentable Spanish data
    """
    rows = []

    for attack in attacks:
        # Translate fields
        country_es = translate_country(attack.get('country', ''))
        sector_es = translate_sector(attack.get('work_sector', ''))
        description_es = translate_description(attack.get('description', ''))

        rows.append({
            'Fecha': attack.get('date', ''),
            'Victima': attack.get('victim', ''),
            'Grupo': attack.get('gang', ''),
            'Sector': sector_es,
            'País': country_es,
            'Sitio web': attack.get('website', '') or '',
            'Hash': attack.get('hash', ''),
            'Descripción': description_es,
        })

    return pd.DataFrame(rows)


def generate_group_summary(attacks: List[Dict]) -> pd.DataFrame:
    """
    Generate attack count by ransomware group.

    Args:
        attacks: List of attack dictionaries

    Returns:
        DataFrame with group names and attack counts, sorted by count descending
    """
    group_counts = Counter(attack.get('gang', 'Unknown') for attack in attacks)

    # Sort by count descending
    sorted_groups = sorted(group_counts.items(), key=lambda x: (-x[1], x[0]))

    return pd.DataFrame(sorted_groups, columns=['Grupo', 'No. de Ataques'])


def generate_country_summary(attacks: List[Dict]) -> pd.DataFrame:
    """
    Generate attack count by country (translated to Spanish).

    Args:
        attacks: List of attack dictionaries

    Returns:
        DataFrame with country names in Spanish and attack counts, sorted by count descending
    """
    # Translate countries first
    countries_es = [translate_country(attack.get('country', '')) for attack in attacks]
    country_counts = Counter(countries_es)

    # Sort by count descending
    sorted_countries = sorted(country_counts.items(), key=lambda x: (-x[1], x[0]))

    return pd.DataFrame(sorted_countries, columns=['País', 'No. de Ataques'])


def generate_sector_summary(attacks: List[Dict]) -> pd.DataFrame:
    """
    Generate attack count by sector (translated to Spanish).

    Args:
        attacks: List of attack dictionaries

    Returns:
        DataFrame with sector names in Spanish and attack counts, sorted by count descending
    """
    # Translate sectors first
    sectors_es = [translate_sector(attack.get('work_sector', '')) for attack in attacks]
    sector_counts = Counter(sectors_es)

    # Sort by count descending
    sorted_sectors = sorted(sector_counts.items(), key=lambda x: (-x[1], x[0]))

    return pd.DataFrame(sorted_sectors, columns=['Sector', 'No. de Ataques'])


def generate_word_document_table(attacks: List[Dict]) -> pd.DataFrame:
    """
    Generate the table format used in Word document (Table 18).

    Args:
        attacks: List of attack dictionaries

    Returns:
        DataFrame matching Word document table format
    """
    rows = []

    for attack in attacks:
        country_es = translate_country(attack.get('country', ''))
        sector_es = translate_sector(attack.get('work_sector', ''))

        rows.append({
            'Fecha': attack.get('date', ''),
            'Victima': attack.get('victim', ''),
            'Grupo': attack.get('gang', ''),
            'Sector': sector_es,
            'País': country_es,
            'Sitio web': attack.get('website', '') or '',
            'Hash': attack.get('hash', ''),
        })

    return pd.DataFrame(rows)


def generate_all_tables(attacks: List[Dict]) -> Dict[str, pd.DataFrame]:
    """
    Generate all report tables from attack data.

    Args:
        attacks: List of attack dictionaries

    Returns:
        Dictionary mapping table names to DataFrames
    """
    return {
        'Sheet': generate_raw_data_table(attacks),
        'datos presentables': generate_presentable_data(attacks),
        'por grupo': generate_group_summary(attacks),
        'por país': generate_country_summary(attacks),
        'por sector': generate_sector_summary(attacks),
    }


def get_report_statistics(attacks: List[Dict]) -> Dict:
    """
    Calculate summary statistics for the report.

    Args:
        attacks: List of attack dictionaries

    Returns:
        Dictionary with statistics
    """
    groups = set(attack.get('gang', '') for attack in attacks if attack.get('gang'))
    countries = set(translate_country(attack.get('country', '')) for attack in attacks)

    return {
        'total_attacks': len(attacks),
        'unique_groups': len(groups),
        'unique_countries': len(countries),
        'top_group': generate_group_summary(attacks).iloc[0]['Grupo'] if attacks else None,
        'top_country': generate_country_summary(attacks).iloc[0]['País'] if attacks else None,
        'top_sector': generate_sector_summary(attacks).iloc[0]['Sector'] if attacks else None,
    }


if __name__ == "__main__":
    # Test with sample data
    sample_attacks = [
        {
            'date': '2025-12-16 12:00:00',
            'victim': 'Test Company 1',
            'gang': 'qilin',
            'country': 'USA',
            'work_sector': 'Services',
            'website': 'www.test1.com',
            'hash': 'abc123',
            'description': 'A test company in the USA.'
        },
        {
            'date': '2025-12-15 10:00:00',
            'victim': 'Test Company 2',
            'gang': 'sinobi',
            'country': 'Germany',
            'work_sector': 'Manufacturing',
            'website': 'www.test2.com',
            'hash': 'def456',
            'description': 'A German manufacturing company.'
        },
        {
            'date': '2025-12-14 08:00:00',
            'victim': 'Test Company 3',
            'gang': 'qilin',
            'country': 'USA',
            'work_sector': 'Healthcare',
            'website': '',
            'hash': 'ghi789',
            'description': '[AI generated] Healthcare provider.'
        },
    ]

    print("Testing data processing...")

    tables = generate_all_tables(sample_attacks)

    for name, df in tables.items():
        print(f"\n=== {name} ===")
        print(df.to_string(index=False))

    print("\n=== Statistics ===")
    stats = get_report_statistics(sample_attacks)
    for key, value in stats.items():
        print(f"  {key}: {value}")
