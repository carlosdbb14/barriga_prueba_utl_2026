# viz/scatter.py
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import sqlite3
from scipy import stats

def generar_scatter():
    conn = sqlite3.connect('db/puestos_2026.db')
    # Cruzamos mesas de CA vs SE
    query = """
    SELECT e1.municipio, e1.mesa, SUM(e1.votos) as votos_CA, SUM(e2.votos) as votos_SE
    FROM escrutinio_mesas e1
    JOIN escrutinio_mesas e2 ON e1.municipio = e2.municipio AND e1.mesa = e2.mesa
    JOIN candidatos c1 ON e1.id_candidato = c1.id_candidato
    JOIN candidatos c2 ON e2.id_candidato = c2.id_candidato
    WHERE c1.corporacion = 'CAMARA' AND c2.corporacion = 'SENADO'
    GROUP BY e1.municipio, e1.mesa
    """
    df = pd.read_sql(query, conn)
    conn.close()

    slope, intercept, r_value, p_value, std_err = stats.linregress(df['votos_CA'], df['votos_SE'])
    
    plt.figure(figsize=(8, 6))
    sns.regplot(data=df, x='votos_CA', y='votos_SE', scatter_kws={'alpha':0.5}, line_kws={'color':'red'})
    plt.title(f"CA vs SE por mesa (r={r_value:.3f})")
    plt.savefig('viz/scatter_ca_se.png', dpi=150)
    
    # Imprimir para el manifest
    print(f"r={r_value:.3f} | pendiente={slope:.3f} | n_mesas={len(df)}")

if __name__ == "__main__":
    generar_scatter()