from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import sqlite3
import os
from scripts.integrated_scraper import IntegratedScraper
import threading
import json
from datetime import datetime
from scripts.api_responses import APIResponseBuilder
from scripts.init_db import init_database

app = Flask(__name__, static_folder='.')
CORS(app)

DB_PATH = 'data/scraping.db'

scraping_status = {
    'is_running': False,
    'current_job': None,
    'pages': 10
}

os.makedirs('data', exist_ok=True)
init_database(DB_PATH)

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/stats')
def get_stats():
    """Retorna estadísticas generales del dashboard"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT COUNT(*) as count FROM employment_data')
        employment_count = cursor.fetchone()['count']
        cursor.execute('SELECT COUNT(*) as count FROM salary_gap_data')
        salary_count = cursor.fetchone()['count']
        cursor.execute('SELECT COUNT(*) as count FROM accident_data')
        accidents_count = cursor.fetchone()['count']
    except Exception as e:
        print(f"[v0] Error en stats: {e}")
        employment_count = 0
        salary_count = 0
        accidents_count = 0
    finally:
        conn.close()
    
    return jsonify({
        'total_records': employment_count + salary_count + accidents_count,
        'employment_records': employment_count,
        'salary_records': salary_count,
        'accidents_records': accidents_count,
        'is_scraping': scraping_status['is_running']
    })

@app.route('/api/employment')
def get_employment_data():
    """Retorna todos los datos de empleo para gráficos y tablas"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT 
                year,
                quarter,
                gender,
                ROUND(CAST(employment_rate AS FLOAT), 2) as employment_rate,
                ROUND(CAST(unemployment_rate AS FLOAT), 2) as unemployment_rate,
                ROUND(CAST(labor_force_participation AS FLOAT), 2) as labor_force_participation,
                source
            FROM employment_data 
            WHERE year IS NOT NULL 
                AND quarter IS NOT NULL 
                AND gender IS NOT NULL
            ORDER BY year DESC, quarter DESC, gender
            LIMIT 500
        ''')
        rows = cursor.fetchall()
        conn.close()
        data = APIResponseBuilder.build_employment_list([dict(row) for row in rows])
        return jsonify(data)
    except Exception as e:
        print(f"[v0] Error en employment endpoint: {e}")
        conn.close()
        return jsonify([])

@app.route('/api/salary-gap')
def get_salary_gap_data():
    """Retorna todos los datos de brecha salarial"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT 
                year,
                quarter,
                occupation,
                ROUND(CAST(male_avg_salary AS FLOAT), 2) as male_avg_salary,
                ROUND(CAST(female_avg_salary AS FLOAT), 2) as female_avg_salary,
                ROUND(CAST(gap_percentage AS FLOAT), 2) as gap_percentage,
                source
            FROM salary_gap_data 
            WHERE year IS NOT NULL 
                AND male_avg_salary IS NOT NULL 
                AND female_avg_salary IS NOT NULL
            ORDER BY year DESC, gap_percentage DESC
            LIMIT 500
        ''')
        rows = cursor.fetchall()
        conn.close()
        data = APIResponseBuilder.build_salary_gap_list([dict(row) for row in rows])
        return jsonify(data)
    except Exception as e:
        print(f"[v0] Error en salary-gap endpoint: {e}")
        conn.close()
        return jsonify([])

@app.route('/api/accidents')
def get_accidents_data():
    """Retorna todos los datos de accidentes laborales"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT 
                year,
                month,
                category,
                gender,
                count,
                source
            FROM accident_data 
            WHERE year IS NOT NULL
            ORDER BY year DESC, category
            LIMIT 500
        ''')
        rows = cursor.fetchall()
        conn.close()
        data = APIResponseBuilder.build_accident_list([dict(row) for row in rows])
        return jsonify(data)
    except Exception as e:
        print(f"[v0] Error en accidents endpoint: {e}")
        conn.close()
        return jsonify([])

@app.route('/api/jobs')
def get_jobs():
    """Retorna historial de jobs de scraping"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT 
                id,
                status,
                started_at,
                completed_at,
                urls_processed,
                records_found
            FROM scraping_jobs
            ORDER BY started_at DESC
            LIMIT 50
        ''')
        rows = cursor.fetchall()
        conn.close()
        data = APIResponseBuilder.build_jobs_list([dict(row) for row in rows])
        return jsonify(data)
    except Exception as e:
        print(f"[v0] Error en jobs endpoint: {e}")
        conn.close()
        return jsonify([])

def run_scraper_background():
    """Ejecuta el scraper en background thread"""
    global scraping_status
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        scraping_status['is_running'] = True
        print("[v0] Estado scraping actualizado: is_running = True")

        cursor.execute('''
            INSERT INTO scraping_jobs (status, started_at)
            VALUES (?, ?)
        ''', ('running', datetime.now()))
        job_id = cursor.lastrowid
        conn.commit()
        print(f"[v0] Job #{job_id} creado")

        pages = scraping_status.get('pages', 10)
        print(f"[v0] Iniciando scraper con max_pages={pages}")
        
        scraper = IntegratedScraper(DB_PATH, max_pages=pages, scraper_timeout=45)
        result = scraper.run_all_scrapers()

        urls_processed = result.get('urls_processed', 0)
        records_found = result.get('records_found', 0)
        
        print(f"[v0] Scraping completado: {urls_processed} URLs, {records_found} registros nuevos")

        # Actualizar job como completado
        cursor.execute('''
            UPDATE scraping_jobs
            SET status = ?, completed_at = ?, urls_processed = ?, records_found = ?
            WHERE id = ?
        ''', ('completed', datetime.now(), urls_processed, records_found, job_id))
        conn.commit()

        scraping_status['current_job'] = {'records_found': records_found, 'urls_processed': urls_processed}

    except Exception as e:
        print(f"[v0] Error en scraping: {e}")
        import traceback
        traceback.print_exc()
        
        cursor.execute('''
            UPDATE scraping_jobs
            SET status = ?, completed_at = ?, error_message = ?
            WHERE id = ?
        ''', ('failed', datetime.now(), str(e), job_id))
        conn.commit()

    finally:
        conn.close()
        scraping_status['is_running'] = False
        print("[v0] Estado scraping actualizado: is_running = False")

@app.route('/api/scrape/start', methods=['POST'])
def start_scraping():
    """Inicia el proceso de scraping"""
    global scraping_status

    if scraping_status['is_running']:
        return jsonify({'error': 'Scraping ya está en ejecución'}), 400

    data = request.get_json() or {}
    pages = data.get('pages', 10)

    try:
        pages = int(pages)
        if pages < 1 or pages > 100:
            pages = 10
    except (ValueError, TypeError):
        pages = 10

    scraping_status['pages'] = pages
    print(f"[v0] Iniciando scraping con {pages} páginas")

    thread = threading.Thread(target=run_scraper_background, daemon=True)
    thread.start()

    return jsonify({'message': f'Scraping iniciado con {pages} páginas'})

@app.route('/api/scrape/status')
def scraping_status_endpoint():
    """Retorna el estado actual del scraping"""
    return jsonify(scraping_status)

@app.route('/api/clear-data', methods=['POST'])
def clear_data():
    """Elimina todos los datos de las tablas, solo si se solicita manualmente desde la UI."""
    conn = None
    try:
        payload = request.get_json(silent=True) or {}
        if not payload.get('manual', False):
            print("[v0] ⚠️ Llamada a /clear-data sin autorización manual (bloqueada)")
            return jsonify({'error': 'Borrado no autorizado'}), 403

        conn = get_db_connection()
        cursor = conn.cursor()
        
        print("[v0] Limpiando todos los datos...")

        # Contar registros antes de borrar
        cursor.execute('SELECT COUNT(*) as count FROM employment_data')
        emp_before = cursor.fetchone()['count']
        cursor.execute('SELECT COUNT(*) as count FROM salary_gap_data')
        sal_before = cursor.fetchone()['count']
        cursor.execute('SELECT COUNT(*) as count FROM accident_data')
        acc_before = cursor.fetchone()['count']
        cursor.execute('SELECT COUNT(*) as count FROM scraping_jobs')
        jobs_before = cursor.fetchone()['count']
        
        total_before = emp_before + sal_before + acc_before + jobs_before

        # Borrar todo
        cursor.execute('DELETE FROM employment_data')
        cursor.execute('DELETE FROM salary_gap_data')
        cursor.execute('DELETE FROM accident_data')
        cursor.execute('DELETE FROM scraping_jobs')
        cursor.execute('DELETE FROM raw_data')  # si existe esta tabla
        conn.commit()

        print(f"[v0] ✓ {total_before} registros eliminados")
        print(f"   - Empleo: {emp_before}")
        print(f"   - Salarios: {sal_before}")
        print(f"   - Accidentes: {acc_before}")
        print(f"   - Jobs: {jobs_before}")

        return jsonify({
            'message': 'Datos eliminados correctamente',
            'records_deleted': total_before,
            'details': {
                'employment': emp_before,
                'salary': sal_before,
                'accidents': acc_before,
                'jobs': jobs_before
            }
        })

    except Exception as e:
        print(f"[v0] Error limpiando datos: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    print("[v0] Inicializando base de datos...")
    init_database(DB_PATH)
    print("[v0] BD lista!")
    print("[v0] Servidor ejecutándose en http://localhost:5000")
    app.run(debug=True, port=5000, use_reloader=False)
