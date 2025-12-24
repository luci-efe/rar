"""Translation module for converting attack data to Spanish."""

import json
import hashlib
from pathlib import Path
from typing import Optional, Dict
import re

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import COUNTRY_TRANSLATIONS, SECTOR_TRANSLATIONS, CACHE_DIR

# Translation cache file
TRANSLATION_CACHE_PATH = CACHE_DIR / "translations_cache.json"

# Load or initialize translation cache
_translation_cache: Dict[str, str] = {}

def _load_translation_cache():
    """Load translation cache from disk."""
    global _translation_cache
    if TRANSLATION_CACHE_PATH.exists():
        try:
            with open(TRANSLATION_CACHE_PATH, 'r', encoding='utf-8') as f:
                _translation_cache = json.load(f)
        except (json.JSONDecodeError, IOError):
            _translation_cache = {}

def _save_translation_cache():
    """Save translation cache to disk."""
    with open(TRANSLATION_CACHE_PATH, 'w', encoding='utf-8') as f:
        json.dump(_translation_cache, f, ensure_ascii=False, indent=2)

# Initialize cache on module load
_load_translation_cache()


def translate_country(country: str) -> str:
    """
    Translate country name from English to Spanish.

    Args:
        country: Country name in English

    Returns:
        Country name in Spanish
    """
    if not country or country.strip() == "":
        return "No disponible"

    country = country.strip()

    # Check direct translation
    if country in COUNTRY_TRANSLATIONS:
        return COUNTRY_TRANSLATIONS[country]

    # Check case-insensitive
    country_lower = country.lower()
    for eng, spa in COUNTRY_TRANSLATIONS.items():
        if eng.lower() == country_lower:
            return spa

    # Return original if no translation found
    return country


def translate_sector(sector: str) -> str:
    """
    Translate sector name from English to Spanish.

    Args:
        sector: Sector name in English

    Returns:
        Sector name in Spanish
    """
    if not sector or sector.strip() == "":
        return "Desconocido"

    sector = sector.strip()

    # Check direct translation
    if sector in SECTOR_TRANSLATIONS:
        return SECTOR_TRANSLATIONS[sector]

    # Check case-insensitive
    sector_lower = sector.lower()
    for eng, spa in SECTOR_TRANSLATIONS.items():
        if eng.lower() == sector_lower:
            return spa

    # Return original if no translation found
    return sector


def translate_description(
    description: str,
    use_cache: bool = True
) -> str:
    """
    Translate description text to Spanish using Google Translate.

    Args:
        description: Description text to translate
        use_cache: Whether to use cached translations

    Returns:
        Translated description in Spanish
    """
    if not description or description.strip() == "":
        return "Detalles no disponibles"

    description = description.strip()

    # Handle special cases
    if description.lower() in ["n/a", "[ai generated] n/a"]:
        return "Detalles no disponibles"

    # Check if already in Spanish (basic heuristic)
    spanish_indicators = ["de", "la", "el", "los", "las", "en", "es", "un", "una"]
    words = description.lower().split()[:10]
    spanish_word_count = sum(1 for w in words if w in spanish_indicators)
    if spanish_word_count >= 3:
        # Likely already in Spanish
        return description

    # Generate cache key
    cache_key = hashlib.md5(description.encode('utf-8')).hexdigest()

    # Check cache
    if use_cache and cache_key in _translation_cache:
        return _translation_cache[cache_key]

    # Check for [AI generated] prefix
    ai_prefix = ""
    clean_description = description
    if description.startswith("[AI generated]"):
        ai_prefix = "[Generado por IA] "
        clean_description = description.replace("[AI generated]", "").strip()

    try:
        from deep_translator import GoogleTranslator

        # Translate using Google Translate
        translator = GoogleTranslator(source='auto', target='es')

        # Handle long text by splitting
        if len(clean_description) > 4500:
            # Split into chunks
            chunks = [clean_description[i:i+4500] for i in range(0, len(clean_description), 4500)]
            translated_chunks = [translator.translate(chunk) for chunk in chunks]
            translated = " ".join(translated_chunks)
        else:
            translated = translator.translate(clean_description)

        result = ai_prefix + translated if translated else description

        # Cache the translation
        _translation_cache[cache_key] = result
        _save_translation_cache()

        return result

    except ImportError:
        # deep_translator not installed, return original
        return ai_prefix + clean_description if ai_prefix else description
    except Exception as e:
        # Translation failed, return original
        print(f"Translation error: {e}")
        return ai_prefix + clean_description if ai_prefix else description


def translate_attack_data(attack: Dict) -> Dict:
    """
    Translate all relevant fields of an attack dictionary to Spanish.

    Args:
        attack: Attack dictionary from the API

    Returns:
        New dictionary with translated fields added
    """
    translated = attack.copy()

    # Add translated fields
    translated['pais_es'] = translate_country(attack.get('country', ''))
    translated['sector_es'] = translate_sector(attack.get('work_sector', ''))
    translated['descripcion_es'] = translate_description(attack.get('description', ''))

    return translated


def batch_translate_attacks(attacks: list, progress_callback=None) -> list:
    """
    Translate a batch of attacks to Spanish.

    Args:
        attacks: List of attack dictionaries
        progress_callback: Optional callback function(current, total) for progress updates

    Returns:
        List of attacks with Spanish translations added
    """
    total = len(attacks)
    translated = []

    for i, attack in enumerate(attacks):
        translated.append(translate_attack_data(attack))

        if progress_callback:
            progress_callback(i + 1, total)

    return translated


if __name__ == "__main__":
    # Test translations
    print("Testing translations...")

    # Test country translations
    test_countries = ["USA", "UK", "Germany", "Mexico", "Unknown", ""]
    print("\nCountry translations:")
    for country in test_countries:
        print(f"  {country!r} -> {translate_country(country)!r}")

    # Test sector translations
    test_sectors = ["Services", "Manufacturing", "Healthcare", "Unknown", ""]
    print("\nSector translations:")
    for sector in test_sectors:
        print(f"  {sector!r} -> {translate_sector(sector)!r}")

    # Test description translation
    test_desc = "This is a test company based in the United States."
    print(f"\nDescription translation:")
    print(f"  Original: {test_desc}")
    print(f"  Translated: {translate_description(test_desc)}")
