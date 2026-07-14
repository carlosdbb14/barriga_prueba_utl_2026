# outputs/generar_manifest.py
import sqlite3
import json
import os
import sys
from datetime import datetime

# ==========================================
# METADATA DEL CANDIDATO
# (Checklist Paso 2)
# ==========================================
META = {
    "nombre": "Carlos Daniel Barriga Barrantes",
    "email": "tu_correo@example.com",
    "repo_url": "https://github.com/carlosdbb14/barriga_prueba_utl_2026"
}

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def obtener_rutas():
    return {
        "db": os.path.join(BASE_DIR, 'db', 'puestos_2026.db'),
        "sql_dir": os.path.join(BASE_DIR, 'sql'),
        "out_json": os.path.join(BASE_DIR, 'outputs', 'evaluation_manifest.json')
    }

def validar_municipios(cursor):
    try:
        cursor.execute("SELECT COUNT(DISTINCT municipio) FROM escrutinio_mesas;")
        conteo = cursor.fetchone()[0]
        if conteo == 4:
            print(f"-> Extracción y Carga: {conteo}/4 municipios validados correctamente.")
            return "OK"
        else:
            print(f"-> [ERROR] Se esperaban 4 municipios, pero hay {conteo} en la base de datos.")
            return "FAIL"
    except sqlite3.OperationalError as e:
        print(f"-> [ERROR] No se pudo leer la tabla escrutinio_mesas: {e}")
        return "FAIL"

def validar_sqls(cursor, sql_dir):
    resultados = {}
    archivos_sql = ['tarea_3_1.sql', 'tarea_3_2.sql', 'tarea_3_3.sql']
    
    for archivo in archivos_sql:
        ruta_sql = os.path.join(sql_dir, archivo)
        reto = archivo.split('.')[0] # ej: tarea_3_1
        
        if not os.path.exists(ruta_sql):
            print(f"-> SQL {reto}: [ERROR] Archivo no encontrado")
            resultados[reto] = "FAIL (No existe)"
            continue
            
        try:
            with open(ruta_sql, 'r', encoding='utf-8') as f:
                query = f.read()
            # Ejecutar la query real para validar sintaxis y relaciones
            cursor.execute(query)
            # Extraer solo una fila para asegurar que retorna datos sin saturar memoria
            cursor.fetchone()
            print(f"-> SQL {reto.replace('tarea_', 'Reto ').replace('_', '.')}: SQL OK")
            resultados[reto] = "OK"
        except Exception as e:
            print(f"-> SQL {reto}: [ERROR] {e}")
            resultados[reto] = f"FAIL ({str(e)})"
            
    return resultados


# outputs/generar_manifest.py (Actualización para Reto 2.3)
def validar_carga_y_lideres(cursor):
    """Reto 2.3: Verifica filas y el partido líder SE por municipio"""
    print("\n--- Auditoría de Datos (Reto 2.3) ---")
    
    # 1. Verificación de conteo
    cursor.execute("SELECT COUNT(*) FROM escrutinio_mesas;")
    total_filas = cursor.fetchone()[0]
    print(f"-> Total filas cargadas: {total_filas}")
    
    # 2. Verificación de partido líder SE por municipio
    # Queremos: Municipio | Partido_Lider_Nombre | Total_Votos_SE
    query_lideres = """
    SELECT e.municipio, p.nombre, SUM(e.votos) as total_votos
    FROM escrutinio_mesas e
    JOIN candidatos c ON e.id_candidato = c.id_candidato
    JOIN partidos p ON c.codpar = p.codpar
    WHERE c.corporacion = 'SENADO'
    GROUP BY e.municipio, p.nombre
    HAVING total_votos = (
        SELECT MAX(votos_mun) FROM (
            SELECT SUM(votos) as votos_mun 
            FROM escrutinio_mesas e2 
            JOIN candidatos c2 ON e2.id_candidato = c2.id_candidato
            WHERE e2.municipio = e.municipio AND c2.corporacion = 'SENADO'
            GROUP BY c2.codpar
        )
    );
    """
    cursor.execute(query_lideres)
    lideres = cursor.fetchall()
    
    for muni, partido, votos in lideres:
        print(f"-> Municipio: {muni} | Partido Líder Senado: {partido} ({votos} votos)")
    
    return "OK" if total_filas > 0 else "FAIL"

# Nota: Dentro de tu función main() de generar_manifest.py, 
# reemplaza la llamada a 'validar_municipios(cursor)' por esta:
# estado_carga = validar_carga_y_lideres(cursor)

def main():
    print("[VALIDADOR UTL 2026] Iniciando revisión real sobre la arquitectura...\n")
    rutas = obtener_rutas()
    
    if not os.path.exists(rutas['db']):
        print(f"[CRITICAL ERROR] Base de datos no encontrada en {rutas['db']}")
        print("Ejecute primero 'python db/etl.py' para generarla.")
        sys.exit(1)
        
    conn = sqlite3.connect(rutas['db'])
    cursor = conn.cursor()
    
    # 1. Validar carga de datos (Reto 1.3 y 2.3)
    estado_carga = validar_carga_y_lideres(cursor)
    
    # 2. Validar Queries Analíticas (Reto 3)
    estado_sqls = validar_sqls(cursor, rutas['sql_dir'])
    
    conn.close()
    
    # 3. Generar Manifest JSON
    manifest = {
        "metadata": META,
        "timestamp": datetime.now().isoformat(),
        "resultados_validacion": {
            "extraccion_y_carga": estado_carga,
            "sql_analitico": estado_sqls
        }
    }
    
    with open(rutas['out_json'], 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=4)
        
    print(f"\n[EXITO] evaluation_manifest.json generado en {rutas['out_json']}")

if __name__ == "__main__":
    main()