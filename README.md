# RAR - Ransomware Attack Report Automation

Automated weekly ransomware report generation system for tracking attacks globally, with special focus on Cinépolis countries and Mexico.

## Features

- Fetch ransomware attack data from [ransomfeed.it](https://ransomfeed.it) API
- Automatic Spanish translation of countries, sectors, and descriptions
- Generate summary tables by group, country, and sector
- Track cumulative attacks in Cinépolis countries (Central America, South America, Spain, Asia)
- Track Mexican attacks year-to-date
- Export to Excel with multiple sheets
- Copy-to-clipboard tables formatted for Word documents
- Web interface for easy report generation

## Requirements

- Python 3.9+
- pip (Python package manager)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/rar.git
cd rar
```

2. Create a virtual environment (recommended):
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser and go to: http://localhost:5000

## Usage

### Generate Weekly Report
1. Go to the main page
2. Select the date range for your report
3. Click "Generar Reporte"
4. View tables, copy to clipboard, or download Excel

### Cinépolis Countries Tracking
1. Go to "Cinépolis Países" in the navigation
2. View cumulative attack data by region and country
3. Use "Copiar para Word" to get formatted tables

### Mexican Attacks
1. Go to "México" in the navigation
2. View all Mexican attacks for the year
3. Copy the table for your Word document

## Project Structure

```
rar/
├── app.py                 # Flask web application
├── config.py              # Configuration and translations
├── requirements.txt       # Python dependencies
├── src/
│   ├── fetcher.py        # API data fetching
│   ├── translator.py     # Spanish translations
│   ├── processor.py      # Table generation
│   ├── tracker.py        # Cumulative data tracking
│   └── exporter.py       # Excel/CSV export
├── templates/            # HTML templates
├── data/
│   ├── cache/           # API response cache
│   └── rar.db           # SQLite database
└── output/              # Generated reports
```

## Tracked Countries

### Cinépolis Presence
- **Central America**: Costa Rica, El Salvador, Guatemala, Honduras, Panama
- **South America**: Colombia, Peru, Brazil, Argentina, Chile
- **Europe**: Spain
- **Asia**: India, Saudi Arabia, Oman, Indonesia

## Data Sources

- Ransomware attack data: [ransomfeed.it](https://api.ransomfeed.it)
- Translations: Google Translate (via deep-translator)

## License

MIT License
