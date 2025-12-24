"""Flask web application for the RAR automation system."""

import os
from datetime import datetime, date, timedelta
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for

# Add project root to path
import sys
sys.path.insert(0, str(Path(__file__).parent))

from config import OUTPUT_DIR, CINEPOLIS_COUNTRIES
from src.fetcher import fetch_ransomware_data, filter_by_date_range
from src.translator import batch_translate_attacks
from src.processor import generate_all_tables, get_report_statistics, generate_word_document_table
from src.tracker import (
    update_tracker_from_attacks, get_mexican_attacks,
    get_all_cinepolis_data, get_tracker_statistics, init_database,
    update_cinepolis_cumulative, get_all_cinepolis_cumulative,
    generate_all_cinepolis_tables, get_cinepolis_cumulative_stats
)
from src.exporter import (
    export_to_excel, export_cinepolis_data, export_mexican_attacks,
    generate_html_table, generate_copyable_text_table
)
from src.charts import generate_all_charts

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Spanish month names
MONTHS_ES = {
    1: 'enero', 2: 'febrero', 3: 'marzo', 4: 'abril',
    5: 'mayo', 6: 'junio', 7: 'julio', 8: 'agosto',
    9: 'septiembre', 10: 'octubre', 11: 'noviembre', 12: 'diciembre'
}

# Ensure database is initialized
init_database()


@app.route('/')
def index():
    """Main dashboard page."""
    # Default to last 7 days
    end_date = date.today()
    start_date = end_date - timedelta(days=6)

    return render_template('index.html',
                         start_date=start_date.isoformat(),
                         end_date=end_date.isoformat(),
                         cinepolis_regions=list(CINEPOLIS_COUNTRIES.keys()))


@app.route('/generate', methods=['POST'])
def generate_report():
    """Generate the weekly report."""
    try:
        # Parse dates from form
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')

        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()

        # Fetch and filter data
        all_data = fetch_ransomware_data(year=end_date.year)
        filtered_data = filter_by_date_range(all_data, start_date, end_date)

        if not filtered_data:
            return render_template('report.html',
                                 error="No se encontraron ataques en el rango de fechas especificado.",
                                 start_date=start_date,
                                 end_date=end_date)

        # Update tracker with new data
        update_tracker_from_attacks(filtered_data)

        # Update cumulative Cinépolis data
        cinepolis_updates = update_cinepolis_cumulative(filtered_data, year=end_date.year)

        # Generate all tables
        tables = generate_all_tables(filtered_data)
        stats = get_report_statistics(filtered_data)

        # Generate Word-compatible table
        word_table = generate_word_document_table(filtered_data)
        tables['tabla word'] = word_table

        # Export to Excel
        excel_path = export_to_excel(tables, start_date=start_date, end_date=end_date)

        # Generate HTML tables for display
        html_tables = {name: generate_html_table(df, f"table-{name.replace(' ', '-')}")
                      for name, df in tables.items()}

        # Generate copyable text tables
        text_tables = {name: generate_copyable_text_table(df)
                      for name, df in tables.items()}

        # Generate charts
        date_range = f"{start_date.day} al {end_date.day} de {MONTHS_ES.get(end_date.month, end_date.strftime('%B'))} de {end_date.year}"
        charts = generate_all_charts(
            tables['por grupo'],
            tables['por país'],
            tables['por sector'],
            date_range=date_range
        )

        # Get tracker statistics
        tracker_stats = get_tracker_statistics(end_date.year)

        return render_template('report.html',
                             tables=html_tables,
                             text_tables=text_tables,
                             charts=charts,
                             stats=stats,
                             tracker_stats=tracker_stats,
                             start_date=start_date,
                             end_date=end_date,
                             attack_count=len(filtered_data),
                             excel_filename=excel_path.name)

    except Exception as e:
        return render_template('report.html',
                             error=f"Error al generar el reporte: {str(e)}",
                             start_date=start_date_str,
                             end_date=end_date_str)


@app.route('/download/<filename>')
def download_file(filename):
    """Download a generated file."""
    file_path = OUTPUT_DIR / filename
    if file_path.exists():
        return send_file(file_path, as_attachment=True)
    return "Archivo no encontrado", 404


@app.route('/cinepolis')
def cinepolis_tracker():
    """Cinépolis countries tracker page - uses cumulative data."""
    year = request.args.get('year', date.today().year, type=int)

    # Use cumulative data instead of tracked_attacks
    cinepolis_data = get_all_cinepolis_cumulative(year)
    tracker_stats = get_tracker_statistics(year)

    # Generate formatted tables (Word-ready format)
    all_tables = generate_all_cinepolis_tables(year)

    # Organize data for template
    html_data = {}
    for region, region_data in cinepolis_data.items():
        html_data[region] = {
            'total_attacks': region_data.get('total_attacks', 0),
            'total_groups': region_data.get('total_groups', 0),
            'countries': {}
        }

        for country, country_data in region_data.get('countries', {}).items():
            summary_df = country_data.get('summary')
            formatted_table = all_tables.get(country)

            if summary_df is not None and not summary_df.empty:
                html_data[region]['countries'][country] = {
                    'total': country_data.get('total', 0),
                    'groups': country_data.get('groups', 0),
                    'table': generate_html_table(summary_df, f"table-{country.replace(' ', '-')}"),
                    'text': generate_copyable_text_table(summary_df),
                    # Word-ready formatted table
                    'formatted_table': generate_html_table(formatted_table, f"formatted-{country.replace(' ', '-')}") if formatted_table is not None else None,
                    'formatted_text': generate_copyable_text_table(formatted_table) if formatted_table is not None else None
                }

    return render_template('cinepolis.html',
                         html_data=html_data,
                         tracker_stats=tracker_stats,
                         year=year,
                         regions=CINEPOLIS_COUNTRIES)


@app.route('/mexico')
def mexico_tracker():
    """Mexican attacks tracker page."""
    year = request.args.get('year', date.today().year, type=int)

    mexican_df = get_mexican_attacks(year)
    tracker_stats = get_tracker_statistics(year)

    html_table = generate_html_table(mexican_df, "table-mexico") if not mexican_df.empty else ""
    text_table = generate_copyable_text_table(mexican_df) if not mexican_df.empty else ""

    return render_template('mexico.html',
                         html_table=html_table,
                         text_table=text_table,
                         attack_count=len(mexican_df),
                         tracker_stats=tracker_stats,
                         year=year)


@app.route('/export/cinepolis')
def export_cinepolis():
    """Export Cinépolis data to Excel."""
    year = request.args.get('year', date.today().year, type=int)
    cinepolis_data = get_all_cinepolis_data(year)
    excel_path = export_cinepolis_data(cinepolis_data, year)
    return send_file(excel_path, as_attachment=True)


@app.route('/export/mexico')
def export_mexico():
    """Export Mexican attacks to Excel."""
    year = request.args.get('year', date.today().year, type=int)
    mexican_df = get_mexican_attacks(year)
    excel_path = export_mexican_attacks(mexican_df, year)
    return send_file(excel_path, as_attachment=True)


@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics."""
    year = request.args.get('year', date.today().year, type=int)
    stats = get_tracker_statistics(year)
    return jsonify(stats)


@app.route('/refresh')
def refresh_data():
    """Refresh data from API and update tracker."""
    try:
        year = request.args.get('year', date.today().year, type=int)
        all_data = fetch_ransomware_data(year=year, use_cache=False)
        added = update_tracker_from_attacks(all_data)

        return jsonify({
            'success': True,
            'message': f'Datos actualizados. {added} nuevos ataques agregados al tracker.',
            'total_fetched': len(all_data),
            'new_attacks': added
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
