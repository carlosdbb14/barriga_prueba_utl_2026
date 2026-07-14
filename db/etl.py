# db/etl.py
import sqlite3
import json
import os
import re

def normalizar(texto):
    """Limpia tildes, convierte a mayúsculas y quita espacios dobles (Reto 2.2)"""
    if not texto: return ""
    texto = texto.upper().strip()
    texto = re.sub(r'[ÁÀÄ]', 'A', texto)
    texto = re.sub(r'[ÉÈË]', 'E', texto)
    texto = re.sub(r'[ÍÌÏ]', 'I', texto)
    texto = re.sub(r'[ÓÒÖ]', 'O', texto)
    texto = re.sub(r'[ÚÙÜ]', 'U', texto)
    return re.sub(r'\s+', ' ', texto)

def run_etl():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, 'puestos_2026.db')
    schema_path = os.path.join(base_dir, 'schema.sql')
    json_path = os.path.join(base_dir, '..', 'sample_data', 'consolidado.json')

    print(f"[ETL] Iniciando proceso en: {db_path}")

    # 1. Crear/Limpiar BD desde el Schema
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    with open(schema_path, 'r', encoding='utf-8') as f:
        cursor.executescript(f.read())

    # 2. Leer datos sintéticos (o reales si hubieran llegado)
    if not os.path.exists(json_path):
        print(f"[ERROR] No se encontró el JSON en {json_path}. Ejecuta primero el scraper.")
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    filas_insertadas = 0
    filas_omitidas = 0

    # 3. Procesar datos (Normalización y Carga)
    for muni_data in data:
        municipio = muni_data.get("municipio")
        for res in muni_data.get("resultados", []):
            try:
                nombre = normalizar(res["candidato"])
                partido_id = res["partido_id"]
                corp = res["corporacion"]
                votos = res["votos"]
                mesa = res["mesa"]

                # Insertar partido (si no existe)
                cursor.execute("INSERT OR IGNORE INTO partidos (codpar, nombre) VALUES (?, ?)", 
                               (partido_id, "PARTIDO_" + str(partido_id)))

                # Insertar candidato
                cursor.execute("INSERT OR IGNORE INTO candidatos (nombre, codpar, corporacion) VALUES (?, ?, ?)", 
                               (nombre, partido_id, corp))
                
                # Obtener ID del candidato
                cursor.execute("SELECT id_candidato FROM candidatos WHERE nombre = ?", (nombre,))
                cand_id = cursor.fetchone()[0]

                # Insertar esctrutinio
                cursor.execute("""
                    INSERT OR IGNORE INTO escrutinio_mesas (municipio, mesa, id_candidato, votos) 
                    VALUES (?, ?, ?, ?)""", (municipio, mesa, cand_id, votos))
                
                filas_insertadas += 1
            except Exception:
                filas_omitidas += 1

    # 4. Registrar Log (Requisito del Reto 2.1)
    cursor.execute("INSERT INTO carga_log (filas_insertadas, filas_omitidas) VALUES (?, ?)", 
                   (filas_insertadas, filas_omitidas))
    
    conn.commit()
    conn.close()
    print(f"[ETL] Éxito: {filas_insertadas} filas cargadas, {filas_omitidas} omitidas.")

if __name__ == "__main__":
    run_etl()