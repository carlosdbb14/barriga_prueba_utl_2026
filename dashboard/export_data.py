import sqlite3
import json
import os

def generar_dashboard():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, 'db', 'puestos_2026.db')
    output_path = os.path.join(base_dir, 'dashboard', 'index.html')
    
    conn = sqlite3.connect(db_path)
    
    # Datos para gráfico (ejemplo: votos por municipio)
    cursor = conn.cursor()
    cursor.execute("SELECT municipio, SUM(votos) FROM escrutinio_mesas GROUP BY municipio")
    data = cursor.fetchall()
    conn.close()
    
    muns = [d[0] for d in data]
    votos = [d[1] for d in data]

    # HTML Autocontenido
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard Electoral</title>
        <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
        <style>
            body {{ font-family: sans-serif; transition: 0.3s; padding: 20px; }}
            .dark-mode {{ background: #121212; color: white; }}
            .card {{ background: #eee; padding: 15px; border-radius: 10px; margin-bottom: 20px; }}
            button {{ padding: 10px; cursor: pointer; }}
        </style>
    </head>
    <body>
        <h1>Dashboard UTL 2026</h1>
        <button onclick="document.body.classList.toggle('dark-mode')">Dark Mode</button>
        <button onclick="downloadCSV()">Descargar CSV</button>
        
        <div id="grafico" class="card"></div>

        <script>
            const data = [{{ x: {muns}, y: {votos}, type: 'bar', marker: {{color: '#007C34'}} }}];
            Plotly.newPlot('grafico', data, {{ title: 'Votos Totales por Municipio' }});

            function downloadCSV() {{
                const csv = "Municipio,Votos\\n" + {muns}.map((m, i) => m + "," + {votos}[i]).join("\\n");
                const blob = new Blob([csv], {{ type: 'text/csv' }});
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url; a.download = 'datos.csv'; a.click();
            }}
        </script>
    </body>
    </html>
    """
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Dashboard generado exitosamente en {output_path}")

if __name__ == "__main__":
    generar_dashboard()