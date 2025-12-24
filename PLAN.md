# Ransomware Attack Report (RAR) Automation System

## Project Overview

This project automates the weekly ransomware report generation process for Cinépolis. It replaces the manual workflow of:
1. Fetching data from ransomfeed.it API via n8n
2. Processing and translating data in Google Sheets
3. Generating summary tables for the Word document report

## Current Manual Workflow Analysis

### Data Source
- **API**: `https://api.ransomfeed.it/date/2025/offset/1000`
- **Fields retrieved**: date, victim, gang, country, work_sector, website, hash, description

### Google Sheets Processing
1. **Sheet "Sheet"** (raw data): Contains original data + 3 translation columns:
   - Idioma identificado (detected language)
   - Descripción Español (Spanish description)
   - País Español (Spanish country name)
   - Sector Español (Spanish sector name)

2. **Sheet "datos presentables"**: Clean presentation with Spanish translations:
   - Fecha, Victima, Grupo, Sector, País, Sitio web, Hash, Descripción

3. **Sheet "por grupo"**: Attack count by ransomware group
4. **Sheet "por país"**: Attack count by country
5. **Sheet "por sector"**: Attack count by sector

### Word Document Tables Required
1. **Table 2**: Attacks by group (Grupo, No. de Ataques)
2. **Table 3**: Attacks by sector (Sector, No. de Ataques)
3. **Table 4**: Attacks by country (País, No. de Ataques)
4. **Table 5**: Mexican attacks during 2025 (Fecha, Víctima, Grupo)
5. **Tables 6-17**: Cinépolis country tracking tables
6. **Table 18**: Full attack data (Fecha, Victima, Grupo, Sector, País, Sitio web, Hash)

### Cinépolis Countries to Track
- **Central America**: Costa Rica, El Salvador, Guatemala, Honduras, Panama
- **South America**: Colombia, Peru, Brazil, Argentina, Chile
- **Europe**: Spain
- **Asia**: India, Saudi Arabia, Oman, Indonesia

---

## Technical Solution

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Web Frontend                              │
│                  (Flask + Bootstrap UI)                          │
│         - Date range selection                                   │
│         - Generate report button                                 │
│         - View/Download tables                                   │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Backend Services                            │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ Data Fetcher │  │  Translator  │  │   Data Processor     │  │
│  │              │  │              │  │                      │  │
│  │ - API calls  │  │ - Countries  │  │ - Summary tables     │  │
│  │ - Filtering  │  │ - Sectors    │  │ - Cinépolis tracker  │  │
│  │ - Caching    │  │ - Desc (AI)  │  │ - Mexican tracker    │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                                                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                     Export Module                          │  │
│  │  - Excel (.xlsx) with multiple sheets                      │  │
│  │  - CSV exports                                             │  │
│  │  - HTML tables for preview                                 │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Data Storage                                  │
│  - SQLite for Cinépolis country tracking (yearly data)          │
│  - SQLite for Mexican attacks tracking (yearly data)            │
│  - JSON cache for API responses                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Project Structure

```
rar/
├── PLAN.md                    # This document
├── requirements.txt           # Python dependencies
├── config.py                  # Configuration (API URLs, countries, etc.)
├── app.py                     # Flask web application
├── templates/                 # HTML templates
│   ├── base.html
│   ├── index.html
│   └── report.html
├── static/                    # CSS/JS assets
│   └── style.css
├── src/
│   ├── __init__.py
│   ├── fetcher.py            # API data fetching and filtering
│   ├── translator.py         # Translation utilities
│   ├── processor.py          # Data processing and table generation
│   ├── tracker.py            # Cinépolis and Mexico attack tracking
│   ├── exporter.py           # Excel/CSV export functionality
│   └── models.py             # Database models
├── data/
│   ├── cache/                # API response cache
│   └── rar.db               # SQLite database for tracking
├── output/                   # Generated reports
└── reference/                # Reference files (existing)
```

### Translation Strategy

#### Country Names (Static Dictionary)
```python
COUNTRY_TRANSLATIONS = {
    "USA": "EE.UU",
    "United States": "EE.UU",
    "UK": "Reino Unido",
    "United Kingdom": "Reino Unido",
    "Germany": "Alemania",
    "France": "Francia",
    "Italy": "Italia",
    "Spain": "España",
    "Brazil": "Brasil",
    "Mexico": "México",
    # ... etc
}
```

#### Sector Names (Static Dictionary)
```python
SECTOR_TRANSLATIONS = {
    "Unknown": "Desconocido",
    "Services": "Servicios",
    "Manufacturing": "Fabricación",
    "Construction": "Construcción",
    "Healthcare": "Servicios de salud",
    "Technologies": "Tecnologías",
    "Attorney": "Abogado",
    "Legal": "Asesoría legal",
    "Logistics": "Logística",
    # ... etc
}
```

#### Descriptions (AI-based Translation)
- Use `deep_translator` library with Google Translate API (free tier)
- Cache translations to avoid repeated API calls
- Handle `[AI generated]` prefix by translating to `[Generado por IA]`
- Handle `N/A` cases with "Detalles no disponibles"

### Data Processing Features

1. **Weekly Report Data**
   - Filter by date range (user-specified start/end dates)
   - Generate "datos presentables" table with all Spanish translations
   - Generate summary counts by group, country, sector

2. **Cinépolis Countries Tracker**
   - Maintain yearly cumulative data for each Cinépolis country
   - Store in SQLite database for persistence
   - Update when new data is fetched
   - Generate summary tables by country and region

3. **Mexican Attacks Tracker**
   - Maintain yearly list of all Mexican attacks
   - Store in SQLite database
   - Auto-update when new Mexican attacks are found

---

## Implementation Details

### Dependencies

```
flask>=3.0.0
requests>=2.31.0
pandas>=2.1.0
openpyxl>=3.1.0
deep-translator>=1.11.0
python-dateutil>=2.8.0
```

### Key Modules

#### 1. fetcher.py
- `fetch_ransomware_data(year: int = 2025, limit: int = 1000) -> List[Dict]`
- `filter_by_date_range(data: List[Dict], start_date: date, end_date: date) -> List[Dict]`
- Implements caching to avoid repeated API calls

#### 2. translator.py
- `translate_country(country: str) -> str`
- `translate_sector(sector: str) -> str`
- `translate_description(description: str, source_lang: str = 'auto') -> str`
- Uses static dictionaries for countries/sectors, Google Translate for descriptions

#### 3. processor.py
- `generate_presentable_data(attacks: List[Dict]) -> pd.DataFrame`
- `generate_group_summary(attacks: List[Dict]) -> pd.DataFrame`
- `generate_country_summary(attacks: List[Dict]) -> pd.DataFrame`
- `generate_sector_summary(attacks: List[Dict]) -> pd.DataFrame`

#### 4. tracker.py
- `get_cinepolis_countries_data(year: int = 2025) -> Dict[str, pd.DataFrame]`
- `get_mexican_attacks(year: int = 2025) -> pd.DataFrame`
- `update_tracking_data(new_attacks: List[Dict])`

#### 5. exporter.py
- `export_to_excel(data: Dict[str, pd.DataFrame], filename: str)`
- `export_to_csv(data: pd.DataFrame, filename: str)`
- Creates multi-sheet Excel files matching Google Sheets format

### Web Frontend Features

1. **Main Dashboard**
   - Date range picker (start date, end date)
   - "Generate Report" button
   - Quick links to view/download tables

2. **Report View**
   - Display all generated tables in HTML format
   - Copy-to-clipboard functionality for each table
   - Download buttons for Excel and individual CSVs

3. **Cinépolis Tracker View**
   - View cumulative data for each tracked country
   - Organized by region (Central America, South America, Spain, Asia)

4. **Mexican Attacks View**
   - Full list of 2025 Mexican attacks
   - Add new attacks manually if needed

---

## Output Formats

### Excel File Structure
The generated Excel file will have the following sheets (matching your current Google Sheets structure):

1. **Sheet1** (Raw + Translations): All columns including translation helper columns
2. **datos presentables**: Clean Spanish data ready for Word
3. **por grupo**: Attack counts by group
4. **por país**: Attack counts by country
5. **por sector**: Attack counts by sector

### Additional Exports
- Individual CSV files for each table
- HTML preview for easy copy-paste to Word
- Cinépolis country tracking tables (separate Excel file)
- Mexican attacks 2025 table (separate Excel file)

---

## Usage Workflow

1. Open web interface at `http://localhost:5000`
2. Select date range for weekly report (e.g., Dec 10-16, 2025)
3. Click "Generate Report"
4. System fetches data, translates, and generates all tables
5. View tables in browser, copy to clipboard, or download Excel
6. Use generated tables directly in Word document

---

## Future Enhancements

- Integration with Word document generation (python-docx)
- Automated chart generation
- Email notification with report attachments
- Scheduled weekly report generation
- Integration with existing n8n workflow for backwards compatibility
