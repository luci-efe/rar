"""Configuration for the RAR (Ransomware Attack Report) automation system."""

import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = DATA_DIR / "cache"
OUTPUT_DIR = BASE_DIR / "output"
DB_PATH = DATA_DIR / "rar.db"

# Ensure directories exist
for d in [DATA_DIR, CACHE_DIR, OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# API Configuration
RANSOMFEED_API_BASE = "https://api.ransomfeed.it"
DEFAULT_YEAR = 2025
DEFAULT_OFFSET = 1000  # API maximum is ~1000 records

# Cinépolis Countries by Region
CINEPOLIS_COUNTRIES = {
    "Centroamérica": ["Costa Rica", "El Salvador", "Guatemala", "Honduras", "Panama"],
    "Sudamérica": ["Colombia", "Peru", "Brazil", "Argentina", "Chile"],
    "España": ["Spain"],
    "Asia": ["India", "Saudi Arabia", "Oman", "Indonesia"],
}

# All Cinépolis countries flattened (with variations for API matching)
CINEPOLIS_COUNTRY_VARIANTS = {
    # Central America
    "Costa Rica": "Costa Rica",
    "El Salvador": "El Salvador",
    "Guatemala": "Guatemala",
    "Honduras": "Honduras",
    "Panama": "Panamá",
    "Panamá": "Panamá",
    # South America
    "Colombia": "Colombia",
    "Peru": "Perú",
    "Perú": "Perú",
    "Brazil": "Brasil",
    "Brasil": "Brasil",
    "Argentina": "Argentina",
    "Chile": "Chile",
    # Europe
    "Spain": "España",
    "España": "España",
    # Asia
    "India": "India",
    "Saudi Arabia": "Arabia Saudita",
    "Oman": "Omán",
    "Omán": "Omán",
    "Indonesia": "Indonesia",
}

# Country translations (English to Spanish)
COUNTRY_TRANSLATIONS = {
    "USA": "EE.UU",
    "United States": "EE.UU",
    "US": "EE.UU",
    "UK": "Reino Unido",
    "United Kingdom": "Reino Unido",
    "Germany": "Alemania",
    "France": "Francia",
    "Italy": "Italia",
    "Spain": "España",
    "Brazil": "Brasil",
    "Mexico": "México",
    "Canada": "Canadá",
    "Australia": "Australia",
    "Netherlands": "Países Bajos",
    "Belgium": "Bélgica",
    "Switzerland": "Suiza",
    "Austria": "Austria",
    "Poland": "Polonia",
    "Sweden": "Suecia",
    "Norway": "Noruega",
    "Denmark": "Dinamarca",
    "Finland": "Finlandia",
    "Portugal": "Portugal",
    "Ireland": "Irlanda",
    "Japan": "Japón",
    "China": "China",
    "South Korea": "Corea del Sur",
    "India": "India",
    "Singapore": "Singapur",
    "Malaysia": "Malasia",
    "Thailand": "Tailandia",
    "Indonesia": "Indonesia",
    "Philippines": "Filipinas",
    "Vietnam": "Vietnam",
    "Taiwan": "Taiwán",
    "Hong Kong": "Hong Kong",
    "New Zealand": "Nueva Zelanda",
    "South Africa": "Sudáfrica",
    "Israel": "Israel",
    "UAE": "EAU",
    "United Arab Emirates": "EAU",
    "Saudi Arabia": "Arabia Saudita",
    "Qatar": "Catar",
    "Kuwait": "Kuwait",
    "Oman": "Omán",
    "Turkey": "Turquía",
    "Russia": "Rusia",
    "Ukraine": "Ucrania",
    "Czech Republic": "República Checa",
    "Czechia": "República Checa",
    "Hungary": "Hungría",
    "Romania": "Rumania",
    "Bulgaria": "Bulgaria",
    "Greece": "Grecia",
    "Argentina": "Argentina",
    "Chile": "Chile",
    "Colombia": "Colombia",
    "Peru": "Perú",
    "Venezuela": "Venezuela",
    "Ecuador": "Ecuador",
    "Uruguay": "Uruguay",
    "Paraguay": "Paraguay",
    "Bolivia": "Bolivia",
    "Costa Rica": "Costa Rica",
    "Panama": "Panamá",
    "Guatemala": "Guatemala",
    "Honduras": "Honduras",
    "El Salvador": "El Salvador",
    "Nicaragua": "Nicaragua",
    "Puerto Rico": "Puerto Rico",
    "Dominican Republic": "República Dominicana",
    "Jamaica": "Jamaica",
    "Trinidad and Tobago": "Trinidad y Tobago",
    "Tunisia": "Túnez",
    "Morocco": "Marruecos",
    "Egypt": "Egipto",
    "Nigeria": "Nigeria",
    "Kenya": "Kenia",
    "Ghana": "Ghana",
    "N/A": "No disponible",
    "[AI generated] N/A": "No disponible",
    "": "No disponible",
    "Unknown": "Desconocido",
}

# Sector translations (English to Spanish)
SECTOR_TRANSLATIONS = {
    # Empty/Unknown
    "Unknown": "Desconocido",
    "": "Desconocido",
    # Services
    "Services": "Servicios",
    "Business Services": "Servicios empresariales",
    "Professional Services": "Servicios profesionales",
    # Manufacturing & Industry
    "Manufacturing": "Fabricación",
    "Construction": "Construcción",
    "Heavy industries": "Industria pesada",
    "Automotive": "Automotriz",
    "Aerospace": "Aeroespacial",
    "Defense": "Defensa",
    "Chemicals": "Química",
    "Pharmaceuticals": "Farmacéutica",
    # Healthcare
    "Healthcare": "Servicios de salud",
    "Health Care": "Servicios de salud",
    "Healthcare services": "Servicios de salud",
    "Health": "Salud",
    "Public Health": "Salud pública",
    "Personal care": "Cuidado personal",
    # Technology
    "Technologies": "Tecnologías",
    "Technology": "Tecnologías",
    "IT": "Tecnologías",
    "Information Technology": "Tecnologías",
    "Information Technologies Consulting": "Consultoría de TI",
    "High-tech": "Alta tecnología",
    # Legal
    "Attorney": "Abogado",
    "Legal": "Asesoría legal",
    "Legal Services": "Asesoría legal",
    "Legal consulting": "Consultoría legal",
    # Consulting & Engineering
    "Consulting": "Consultoría",
    "Engineering consulting": "Consultoría de ingeniería",
    "Architecture": "Arquitectura",
    "Engineering": "Ingeniería",
    # Finance & Banking
    "Finance": "Finanzas",
    "Financial Services": "Servicios financieros",
    "Financial organizations": "Organizaciones financieras",
    "Banking": "Banca",
    "Banking institutions": "Instituciones bancarias",
    "Insurance": "Seguros",
    # Real Estate
    "Real Estate": "Bienes raíces",
    "Real Estate / Real Estate Management": "Bienes raíces",
    # Retail & Commerce
    "Retail": "Comercio minorista",
    "Retail (distribution)": "Comercio minorista",
    "Wholesale": "Comercio mayorista",
    "Shops": "Comercio",
    # Logistics & Transport
    "Logistics": "Logística",
    "Transportation": "Transporte",
    "Transport": "Transporte",
    "Airlines": "Aerolíneas",
    # Education
    "Education": "Educación",
    "Universities": "Universidades",
    "Training": "Capacitación",
    # Government & Public
    "Government": "Gobierno",
    "Government and administrations": "Gobierno y administración",
    "Public Administration": "Administración pública",
    "Public sector": "Sector público",
    "Non-profit": "Sin fines de lucro",
    "Charity associations": "Asociaciones benéficas",
    # Energy & Utilities
    "Energy": "Energía",
    "Utilities": "Servicios públicos",
    "Oil & Gas": "Petróleo y gas",
    "Mining": "Minería",
    # Agriculture & Food
    "Agriculture": "Agricultura",
    "Agriculture and agribusiness": "Agricultura y agroindustria",
    "Food & Beverage": "Alimentos y bebidas",
    "Food and drinks businesses": "Alimentos y bebidas",
    # Hospitality & Tourism
    "Hospitality": "Hospitalidad",
    "Hotel": "Hotelería",
    # Entertainment & Media
    "Entertainment": "Entretenimiento",
    "Culture and entertainment": "Cultura y entretenimiento",
    "Culture": "Cultura",
    "Media": "Medios",
    "Medias and audiovisual": "Medios y audiovisual",
    "Sports": "Deportes",
    # Marketing
    "Marketing": "Marketing",
    # Telecommunications
    "Telecommunications": "Telecomunicaciones",
    # Luxury
    "Luxury": "Lujo",
}

# Mexican country identifiers
MEXICO_VARIANTS = ["Mexico", "México", "MX"]
