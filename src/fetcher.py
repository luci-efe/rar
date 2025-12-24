"""Data fetcher module for ransomware attack data from ransomfeed.it API."""

import json
import hashlib
from datetime import datetime, date
from pathlib import Path
from typing import List, Dict, Optional
import requests

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import RANSOMFEED_API_BASE, DEFAULT_YEAR, DEFAULT_OFFSET, CACHE_DIR


def get_cache_path(year: int, offset: int) -> Path:
    """Generate cache file path for given parameters."""
    cache_key = f"ransomfeed_{year}_{offset}"
    return CACHE_DIR / f"{cache_key}.json"


def fetch_ransomware_data(
    year: int = DEFAULT_YEAR,
    offset: int = DEFAULT_OFFSET,
    use_cache: bool = True,
    cache_max_age_hours: int = 1,
    max_retries: int = 3
) -> List[Dict]:
    """
    Fetch ransomware attack data from the ransomfeed.it API.

    Args:
        year: Year to fetch data for
        offset: Maximum number of records to fetch (the API limit parameter)
        use_cache: Whether to use cached data if available
        cache_max_age_hours: Maximum age of cache in hours before refreshing
        max_retries: Number of retries on failure

    Returns:
        List of attack dictionaries
    """
    import time

    cache_path = get_cache_path(year, offset)

    # Check cache
    if use_cache and cache_path.exists():
        cache_stat = cache_path.stat()
        cache_age_hours = (datetime.now().timestamp() - cache_stat.st_mtime) / 3600

        if cache_age_hours < cache_max_age_hours:
            with open(cache_path, 'r', encoding='utf-8') as f:
                cached_data = json.load(f)
                # Only use cache if it has reasonable data
                if len(cached_data) >= offset * 0.5:
                    return cached_data

    # Fetch from API with retries
    url = f"{RANSOMFEED_API_BASE}/date/{year}/offset/{offset}"

    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=60, headers={
                'User-Agent': 'RAR-Automation/1.0',
                'Accept': 'application/json'
            })
            response.raise_for_status()
            data = response.json()

            # Cache the response if we got good data
            if data:
                with open(cache_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

            return data

        except requests.RequestException as e:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
                continue

            # If all retries failed but cache exists, use stale cache
            if cache_path.exists():
                with open(cache_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            raise Exception(f"Failed to fetch data after {max_retries} attempts: {e}")

    return []


def parse_date(date_str: str) -> Optional[datetime]:
    """Parse date string from API format."""
    if not date_str:
        return None

    try:
        # Handle format: "2025-12-16 23:51:35"
        return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        try:
            # Handle format: "2025-12-16"
            return datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return None


def filter_by_date_range(
    data: List[Dict],
    start_date: date,
    end_date: date
) -> List[Dict]:
    """
    Filter attack data by date range.

    Args:
        data: List of attack dictionaries
        start_date: Start date (inclusive)
        end_date: End date (inclusive)

    Returns:
        Filtered list of attacks within the date range
    """
    filtered = []

    # Convert dates to datetime for comparison
    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date, datetime.max.time())

    for attack in data:
        attack_date = parse_date(attack.get('date', ''))

        if attack_date and start_dt <= attack_date <= end_dt:
            filtered.append(attack)

    # Sort by date descending (newest first)
    filtered.sort(key=lambda x: x.get('date', ''), reverse=True)

    return filtered


def filter_by_country(data: List[Dict], countries: List[str]) -> List[Dict]:
    """
    Filter attack data by country.

    Args:
        data: List of attack dictionaries
        countries: List of country names to filter for

    Returns:
        Filtered list of attacks for the specified countries
    """
    countries_lower = [c.lower() for c in countries]

    return [
        attack for attack in data
        if attack.get('country', '').lower() in countries_lower
    ]


def get_weekly_data(
    end_date: Optional[date] = None,
    days: int = 7,
    year: int = DEFAULT_YEAR
) -> List[Dict]:
    """
    Get ransomware data for a week ending on the specified date.

    Args:
        end_date: End date of the week (defaults to today)
        days: Number of days to include (default 7)
        year: Year to fetch data for

    Returns:
        List of attacks for the specified week
    """
    from datetime import timedelta

    if end_date is None:
        end_date = date.today()

    start_date = end_date - timedelta(days=days - 1)

    all_data = fetch_ransomware_data(year=year)
    return filter_by_date_range(all_data, start_date, end_date)


if __name__ == "__main__":
    # Test the fetcher
    from datetime import timedelta

    print("Fetching ransomware data...")
    data = fetch_ransomware_data()
    print(f"Total records: {len(data)}")

    # Test date filtering
    end = date(2025, 12, 16)
    start = date(2025, 12, 10)
    filtered = filter_by_date_range(data, start, end)
    print(f"Records from {start} to {end}: {len(filtered)}")

    if filtered:
        print("\nFirst 3 records:")
        for attack in filtered[:3]:
            print(f"  - {attack['date']}: {attack['victim']} ({attack['gang']})")
