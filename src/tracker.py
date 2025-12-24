"""
Tracker module for Cinépolis countries and Mexican attacks.

Maintains persistent tracking of attacks in:
1. Countries where Cinépolis has presence
2. Mexican attacks throughout the year
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from collections import Counter
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    DB_PATH, CINEPOLIS_COUNTRIES, CINEPOLIS_COUNTRY_VARIANTS,
    MEXICO_VARIANTS, COUNTRY_TRANSLATIONS
)


def get_db_connection():
    """Get SQLite database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize the database with required tables."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Table for all tracked attacks (Cinépolis countries + Mexico)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tracked_attacks (
            id INTEGER PRIMARY KEY,
            hash TEXT UNIQUE NOT NULL,
            date TEXT NOT NULL,
            victim TEXT,
            gang TEXT,
            country TEXT,
            country_es TEXT,
            work_sector TEXT,
            sector_es TEXT,
            website TEXT,
            description TEXT,
            description_es TEXT,
            is_mexico BOOLEAN DEFAULT 0,
            is_cinepolis_country BOOLEAN DEFAULT 0,
            year INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Index for faster queries
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_country ON tracked_attacks(country)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_year ON tracked_attacks(year)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_is_mexico ON tracked_attacks(is_mexico)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_hash ON tracked_attacks(hash)')

    conn.commit()
    conn.close()


def normalize_country(country: str) -> str:
    """Normalize country name for comparison."""
    if not country:
        return ""
    return country.strip().lower()


def is_mexico(country: str) -> bool:
    """Check if country is Mexico."""
    normalized = normalize_country(country)
    return any(normalize_country(m) == normalized for m in MEXICO_VARIANTS)


def is_cinepolis_country(country: str) -> bool:
    """Check if country is a Cinépolis country."""
    normalized = normalize_country(country)
    return any(normalize_country(c) == normalized for c in CINEPOLIS_COUNTRY_VARIANTS.keys())


def get_cinepolis_country_spanish(country: str) -> str:
    """Get the Spanish name for a Cinépolis country."""
    for eng, spa in CINEPOLIS_COUNTRY_VARIANTS.items():
        if normalize_country(eng) == normalize_country(country):
            return spa
    return country


def add_attack_to_tracker(attack: Dict, country_es: str, sector_es: str, description_es: str) -> bool:
    """
    Add an attack to the tracker if it's from Mexico or a Cinépolis country.

    Args:
        attack: Attack dictionary from the API
        country_es: Spanish translation of country
        sector_es: Spanish translation of sector
        description_es: Spanish translation of description

    Returns:
        True if attack was added, False if already exists or not tracked
    """
    country = attack.get('country', '')

    # Check if this is a tracked country
    is_mex = is_mexico(country)
    is_cin = is_cinepolis_country(country)

    if not is_mex and not is_cin:
        return False

    # Parse year from date
    date_str = attack.get('date', '')
    try:
        year = int(date_str[:4])
    except (ValueError, IndexError):
        year = datetime.now().year

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute('''
            INSERT OR IGNORE INTO tracked_attacks
            (hash, date, victim, gang, country, country_es, work_sector, sector_es,
             website, description, description_es, is_mexico, is_cinepolis_country, year)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            attack.get('hash', ''),
            date_str,
            attack.get('victim', ''),
            attack.get('gang', ''),
            country,
            country_es,
            attack.get('work_sector', ''),
            sector_es,
            attack.get('website', ''),
            attack.get('description', ''),
            description_es,
            is_mex,
            is_cin,
            year
        ))

        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False

    finally:
        conn.close()


def update_tracker_from_attacks(attacks: List[Dict], translations: Dict[str, Dict] = None):
    """
    Update the tracker database with new attacks.

    Args:
        attacks: List of attack dictionaries
        translations: Optional pre-computed translations {hash: {country_es, sector_es, description_es}}
    """
    from src.translator import translate_country, translate_sector, translate_description

    added_count = 0

    for attack in attacks:
        hash_key = attack.get('hash', '')

        if translations and hash_key in translations:
            trans = translations[hash_key]
            country_es = trans.get('country_es', translate_country(attack.get('country', '')))
            sector_es = trans.get('sector_es', translate_sector(attack.get('work_sector', '')))
            description_es = trans.get('description_es', translate_description(attack.get('description', '')))
        else:
            country_es = translate_country(attack.get('country', ''))
            sector_es = translate_sector(attack.get('work_sector', ''))
            # Skip full description translation for performance during batch update
            description_es = attack.get('description', '')

        if add_attack_to_tracker(attack, country_es, sector_es, description_es):
            added_count += 1

    return added_count


def get_mexican_attacks(year: int = 2025) -> pd.DataFrame:
    """
    Get all Mexican attacks for a given year.

    Args:
        year: Year to query

    Returns:
        DataFrame with Mexican attacks
    """
    conn = get_db_connection()

    query = '''
        SELECT date as Fecha, victim as Víctima, gang as Grupo
        FROM tracked_attacks
        WHERE is_mexico = 1 AND year = ?
        ORDER BY date DESC
    '''

    df = pd.read_sql_query(query, conn, params=(year,))
    conn.close()

    # Format date for display
    if not df.empty:
        df['Fecha'] = pd.to_datetime(df['Fecha']).dt.strftime('%d/%m/%Y')

    return df


def get_cinepolis_country_attacks(country: str, year: int = 2025) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Get attack data for a specific Cinépolis country.

    Args:
        country: Country name (English or Spanish)
        year: Year to query

    Returns:
        Tuple of (full_attacks_df, group_summary_df)
    """
    conn = get_db_connection()

    # Normalize country for matching
    country_variants = []
    for eng, spa in CINEPOLIS_COUNTRY_VARIANTS.items():
        if normalize_country(eng) == normalize_country(country) or \
           normalize_country(spa) == normalize_country(country):
            country_variants.extend([eng, spa])

    if not country_variants:
        country_variants = [country]

    # Build query with all variants
    placeholders = ','.join('?' * len(country_variants))
    params = country_variants + [year]

    query = f'''
        SELECT date, victim, gang, country_es, sector_es, website, hash
        FROM tracked_attacks
        WHERE (country IN ({placeholders}) OR country_es IN ({placeholders}))
        AND year = ?
        ORDER BY date DESC
    '''

    # Adjust params for double IN clause
    params = country_variants + country_variants + [year]

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    if df.empty:
        return df, pd.DataFrame(columns=['Grupo', 'No. de ataques'])

    # Generate group summary
    group_counts = df['gang'].value_counts().reset_index()
    group_counts.columns = ['Grupo', 'No. de ataques']

    return df, group_counts


def get_cinepolis_region_summary(region: str, year: int = 2025) -> Dict:
    """
    Get summary for a Cinépolis region.

    Args:
        region: Region name (e.g., "Centroamérica", "Sudamérica", "España", "Asia")
        year: Year to query

    Returns:
        Dictionary with region summary and per-country data
    """
    if region not in CINEPOLIS_COUNTRIES:
        return {}

    countries = CINEPOLIS_COUNTRIES[region]
    result = {
        'region': region,
        'countries': {},
        'total_attacks': 0,
        'total_groups': set()
    }

    for country in countries:
        attacks_df, summary_df = get_cinepolis_country_attacks(country, year)
        country_es = get_cinepolis_country_spanish(country)

        if not attacks_df.empty:
            result['countries'][country_es] = {
                'attacks': attacks_df,
                'summary': summary_df,
                'total': len(attacks_df),
                'groups': len(summary_df)
            }
            result['total_attacks'] += len(attacks_df)
            result['total_groups'].update(attacks_df['gang'].unique())

    result['total_groups'] = len(result['total_groups'])

    return result


def get_all_cinepolis_data(year: int = 2025) -> Dict[str, Dict]:
    """
    Get all Cinépolis country data organized by region.

    Args:
        year: Year to query

    Returns:
        Dictionary mapping region names to their data
    """
    return {
        region: get_cinepolis_region_summary(region, year)
        for region in CINEPOLIS_COUNTRIES.keys()
    }


def get_tracker_statistics(year: int = 2025) -> Dict:
    """
    Get overall statistics from the tracker.

    Args:
        year: Year to query

    Returns:
        Dictionary with statistics
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    stats = {}

    # Mexican attacks count
    cursor.execute('SELECT COUNT(*) FROM tracked_attacks WHERE is_mexico = 1 AND year = ?', (year,))
    stats['mexican_attacks'] = cursor.fetchone()[0]

    # Cinépolis country attacks count
    cursor.execute('SELECT COUNT(*) FROM tracked_attacks WHERE is_cinepolis_country = 1 AND year = ?', (year,))
    stats['cinepolis_attacks'] = cursor.fetchone()[0]

    # Unique groups attacking Cinépolis countries
    cursor.execute('SELECT COUNT(DISTINCT gang) FROM tracked_attacks WHERE is_cinepolis_country = 1 AND year = ?', (year,))
    stats['cinepolis_groups'] = cursor.fetchone()[0]

    conn.close()

    return stats


# ============================================================
# CUMULATIVE CINÉPOLIS DATA FUNCTIONS
# ============================================================

def init_cumulative_table():
    """Initialize the cumulative tracking table."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cinepolis_cumulative (
            id INTEGER PRIMARY KEY,
            country TEXT NOT NULL,
            gang TEXT NOT NULL,
            attack_count INTEGER DEFAULT 0,
            year INTEGER NOT NULL,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(country, gang, year)
        )
    ''')
    conn.commit()
    conn.close()


def update_cinepolis_cumulative(attacks: List[Dict], year: int = 2025):
    """
    Update cumulative Cinépolis country data with new attacks.

    Args:
        attacks: List of attack dictionaries from the weekly report
        year: Year to update

    Returns:
        Dictionary with update counts per country
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    updates = {}

    for attack in attacks:
        country = attack.get('country', '')
        gang = attack.get('gang', '')

        if not gang:
            continue

        # Check if it's a Cinépolis country
        if not is_cinepolis_country(country):
            continue

        country_es = get_cinepolis_country_spanish(country)

        # Update or insert
        cursor.execute('''
            INSERT INTO cinepolis_cumulative (country, gang, attack_count, year)
            VALUES (?, ?, 1, ?)
            ON CONFLICT(country, gang, year) DO UPDATE SET
                attack_count = attack_count + 1,
                last_updated = CURRENT_TIMESTAMP
        ''', (country_es, gang, year))

        if country_es not in updates:
            updates[country_es] = 0
        updates[country_es] += 1

    conn.commit()
    conn.close()

    return updates


def get_cinepolis_cumulative_summary(country: str, year: int = 2025) -> pd.DataFrame:
    """
    Get cumulative attack summary for a Cinépolis country.

    Args:
        country: Country name (Spanish)
        year: Year to query

    Returns:
        DataFrame with group names and attack counts, sorted by count descending
    """
    conn = get_db_connection()

    query = '''
        SELECT gang as Grupo, attack_count as "No. de ataques"
        FROM cinepolis_cumulative
        WHERE country = ? AND year = ?
        ORDER BY attack_count DESC, gang ASC
    '''

    df = pd.read_sql_query(query, conn, params=(country, year))
    conn.close()

    return df


def get_cinepolis_cumulative_stats(country: str, year: int = 2025) -> Tuple[int, int]:
    """
    Get total attacks and groups for a Cinépolis country.

    Returns:
        Tuple of (total_attacks, total_groups)
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT COALESCE(SUM(attack_count), 0), COUNT(DISTINCT gang)
        FROM cinepolis_cumulative
        WHERE country = ? AND year = ?
    ''', (country, year))

    result = cursor.fetchone()
    conn.close()

    return (result[0], result[1])


def get_all_cinepolis_cumulative(year: int = 2025) -> Dict[str, Dict]:
    """
    Get all Cinépolis cumulative data organized by region.

    Returns:
        Dictionary with region -> country -> {summary_df, total, groups}
    """
    # Map countries to their regions
    country_to_region = {}
    for region, countries in CINEPOLIS_COUNTRIES.items():
        for country in countries:
            country_es = get_cinepolis_country_spanish(country)
            country_to_region[country_es] = region

    result = {region: {'countries': {}, 'total_attacks': 0, 'total_groups': 0}
              for region in CINEPOLIS_COUNTRIES.keys()}

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get all countries with data
    cursor.execute('''
        SELECT DISTINCT country FROM cinepolis_cumulative WHERE year = ?
    ''', (year,))

    countries_with_data = [row[0] for row in cursor.fetchall()]
    conn.close()

    for country in countries_with_data:
        region = country_to_region.get(country)
        if not region:
            continue

        summary_df = get_cinepolis_cumulative_summary(country, year)
        total, groups = get_cinepolis_cumulative_stats(country, year)

        result[region]['countries'][country] = {
            'summary': summary_df,
            'total': total,
            'groups': groups
        }
        result[region]['total_attacks'] += total
        result[region]['total_groups'] += groups

    return result


def generate_cinepolis_table_small(country: str, year: int = 2025) -> pd.DataFrame:
    """
    Generate small format table (2 columns) for countries with few attacks.
    Used for: El Salvador, Guatemala, Panama, Saudi Arabia, Oman

    Format:
    | Country | Country        |
    | Grupo   | No. de ataques |
    | Gang1   | Count1         |
    """
    summary = get_cinepolis_cumulative_summary(country, year)

    if summary.empty:
        return pd.DataFrame({country: [country, 'Grupo'], 'col2': [country, 'No. de ataques']})

    rows = [
        {country: country, 'col2': country},
        {country: 'Grupo', 'col2': 'No. de ataques'}
    ]

    for _, row in summary.iterrows():
        rows.append({country: row['Grupo'], 'col2': str(row['No. de ataques'])})

    return pd.DataFrame(rows)


def generate_cinepolis_table_large(country: str, year: int = 2025) -> pd.DataFrame:
    """
    Generate large format table (4 columns) for countries with many attacks.
    Used for: Colombia, Brazil, Argentina, Chile, Spain, India, Indonesia

    Format:
    | {N} grupos | Country | Country        | {M} ataques |
    | {N} grupos | Grupo   | No. de ataques | {M} ataques |
    | {N} grupos | Gang1   | Count1         | {M} ataques |
    """
    summary = get_cinepolis_cumulative_summary(country, year)
    total, groups = get_cinepolis_cumulative_stats(country, year)

    groups_label = f"{groups} grupos"
    attacks_label = f"{total} ataques"

    if summary.empty:
        return pd.DataFrame({
            'col1': [groups_label, groups_label],
            'col2': [country, 'Grupo'],
            'col3': [country, 'No. de ataques'],
            'col4': [attacks_label, attacks_label]
        })

    rows = [
        {'col1': groups_label, 'col2': country, 'col3': country, 'col4': attacks_label},
        {'col1': groups_label, 'col2': 'Grupo', 'col3': 'No. de ataques', 'col4': attacks_label}
    ]

    for _, row in summary.iterrows():
        rows.append({
            'col1': groups_label,
            'col2': row['Grupo'],
            'col3': str(row['No. de ataques']),
            'col4': attacks_label
        })

    return pd.DataFrame(rows)


# Countries that use small vs large format
SMALL_FORMAT_COUNTRIES = ['El Salvador', 'Guatemala', 'Panamá', 'Arabia Saudita', 'Omán']
LARGE_FORMAT_COUNTRIES = ['Colombia', 'Brasil', 'Argentina', 'Chile', 'España', 'India', 'Indonesia', 'Perú']


def generate_cinepolis_table(country: str, year: int = 2025) -> pd.DataFrame:
    """Generate the appropriate table format for a country."""
    if country in SMALL_FORMAT_COUNTRIES:
        return generate_cinepolis_table_small(country, year)
    else:
        return generate_cinepolis_table_large(country, year)


def generate_all_cinepolis_tables(year: int = 2025) -> Dict[str, pd.DataFrame]:
    """
    Generate all Cinépolis country tables in the correct format.

    Returns:
        Dictionary mapping country names to their formatted DataFrames
    """
    result = {}

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT country FROM cinepolis_cumulative WHERE year = ?', (year,))
    countries = [row[0] for row in cursor.fetchall()]
    conn.close()

    for country in countries:
        result[country] = generate_cinepolis_table(country, year)

    return result


# Initialize database on module import
init_database()
init_cumulative_table()


if __name__ == "__main__":
    # Test the tracker
    print("Testing tracker module...")

    # Add some test attacks
    test_attacks = [
        {
            'hash': 'test_hash_1',
            'date': '2025-12-16 12:00:00',
            'victim': 'Test Mexico Company',
            'gang': 'testgang',
            'country': 'Mexico',
            'work_sector': 'Services',
            'website': 'www.test.mx',
            'description': 'Test Mexican company'
        },
        {
            'hash': 'test_hash_2',
            'date': '2025-12-15 10:00:00',
            'victim': 'Test Colombia Company',
            'gang': 'qilin',
            'country': 'Colombia',
            'work_sector': 'Manufacturing',
            'website': 'www.test.co',
            'description': 'Test Colombian company'
        },
    ]

    added = update_tracker_from_attacks(test_attacks)
    print(f"Added {added} attacks to tracker")

    print("\nMexican attacks:")
    mexican = get_mexican_attacks(2025)
    print(mexican.to_string(index=False) if not mexican.empty else "No attacks")

    print("\nTracker statistics:")
    stats = get_tracker_statistics(2025)
    for key, value in stats.items():
        print(f"  {key}: {value}")
