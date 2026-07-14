# viz/heatmap.py
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import sqlite3
import os

def generar_heatmap():
    conn = sqlite3.connect('db/puestos_2026.db')
    # Top 8 candidatos CA a nivel global
    query = """
    SELECT c.nombre, e.municipio, SUM(e.votos) as total_votos
    FROM escrutinio_mesas e
    JOIN candidatos c ON e.id_candidato = c.id_candidato
    WHERE c.corporacion = 'CAMARA'
    GROUP BY c.nombre, e.municipio
    """
    df = pd.read_sql(query, conn)
    conn.close()

    # Pivotar para heatmap: filas=nombre, columnas=municipio
    pivot = df.pivot(index='nombre', columns='municipio', values='total_votos').fillna(0)
    # Calcular % por columna (municipio)
    pivot_pct = pivot.div(pivot.sum(axis=0), axis=1) * 100
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(pivot_pct.head(8), annot=True, fmt=".1f", cmap="YlGnBu")
    plt.title("Top 8 Candidatos Cámara (% de votos por municipio)")
    plt.tight_layout()
    plt.savefig('viz/heatmap_municipios.png', dpi=150)
    print("-> viz/heatmap_municipios.png generado.")

if __name__ == "__main__":
    generar_heatmap()