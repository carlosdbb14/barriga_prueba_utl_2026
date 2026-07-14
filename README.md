# BARRIGA — Prueba Técnica UTL Senado 2026

## Candidato
* **Nombre:** Carlos Daniel Barriga Barrantes
* **Email:** [Tu Email]

## Instalación
```bash
git clone [https://github.com/carlosdbb14/BARRIGA_prueba_utl_2026.git](https://github.com/carlosdbb14/BARRIGA_prueba_utl_2026.git)
cd BARRIGA_prueba_utl_2026
pixi install
# O en su defecto:
pip install -r requirements.txt

```

## Pipeline de ejecución

El flujo de trabajo está diseñado para ser modular y ejecutable mediante una secuencia lógica:

1. **Extracción:** `python scraper/scraper.py` (Genera/Captura datos en `sample_data/`).
2. **ETL:** `python db/etl.py` (Normaliza datos y puebla `db/puestos_2026.db`).
3. **Validación:** `python outputs/generar_manifest.py` (Verifica integridad y genera el manifiesto del Reto 1.3).
4. **Dashboard:** `python dashboard/export_data.py` (Genera `dashboard/index.html`).

## API

Se implementó el scraper apuntando al endpoint oficial `https://resultadospreccongreso2026.registraduria.gov.co/api/v1/resultados` utilizando la librería `requests`.

**Nota Técnica sobre el Reto 1.1 (Mapeo de API):**
Durante el desarrollo, se presentaron bloqueos externos (HTTP 503) e indisponibilidad de la documentación técnica. Ante la ausencia de archivos de respaldo (`sample_data/`), se implementó una **Decisión Arquitectónica (Fallback)**: un generador de datos sintéticos que permite la continuidad del pipeline ETL sin interrupciones, simulando los casos borde requeridos para la evaluación de SQL.

## Municipios en la BD

El pipeline procesa los siguientes municipios (configurados en el parámetro de ejecución):

* Tunja
* Paipa
* Sogamoso
* Duitama

## Hallazgos principales

1. **Discrepancia de Atribución:** el top de Cámara no siempre coincide con la atribución de Senado debido a la dispersión del voto en las listas, los colombianos por lo general son apoliticos, y no tienden a tener necsariamente lealtad a un partido, por lo cual pueden suceder fenomenos como personas votando en camara a un partido y en senado a otro de incluso ideologias diferentes, por otra parte, el uso de coaliciones, alianza o listas cerradas tambien afecta el hecho de que los votos de camara a un partido no se traduzcan automaticamente a senado.

2. **Normalización Crítica:** El proceso de limpieza de nombres (remoción de tildes y normalización de espacios) fue fundamental para eliminar duplicados en la base de datos de candidatos, optimizando el rendimiento de las queries analíticas.

## Bonus implementados

* **1.2 Flag --preflight:** Implementado en el scraper para validar conexión antes de iniciar la carga.
* **2.1 Índices SQLite:** Aplicados en `schema.sql` sobre las columnas `municipio`, `corporacion` y `id_candidato` para reducir el tiempo de respuesta en los joins analíticos.
* **3.3 Interpretación:** El README incluye análisis sobre la desviación entre el éxito electoral de Cámara y la conversión de votos a Senado.
* **4 Dashboard:** Integrado con Dark Mode (CSS custom properties) y botón funcional de exportación a CSV.